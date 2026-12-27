import { execSync } from 'node:child_process';
import { contributeUrl, subjectSigla, subjectUrl, type Subject } from './routes';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateSync } from 'node:zlib';
import { getCollection, type CollectionEntry } from 'astro:content';

/**
 * Cifras del catálogo, calculadas en build.
 *
 * Todo lo que enseñan las fichas (preguntas, fichas, páginas de PDF, fecha
 * de la última subida, la pegatina de «nuevo») sale de aquí y de nada
 * escrito a mano: se añade un material, se hace commit y la portada cambia
 * sola. Si el build corre sin historial de git, las fechas se omiten y no
 * salen pegatinas; nada más se rompe.
 */

export type Material = CollectionEntry<'materials'>;

const QUESTION_TYPES = ['test', 'vf', 'reveal', 'examen'];
const CARD_TYPES = ['flashcards', 'glosario'];

/** Días que una asignatura lleva la pegatina de «nuevo». */
export const NEW_DAYS = 15;

/** Separador de miles a mano: `toLocaleString` depende del ICU del build. */
export const es = (n: number) => n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');

const MONTHS = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];

/** `2026-12-07` → `7 dic 2026` (o `7 dic` sin año). */
export function fmtDate(iso: string, withYear = true): string {
  const [y, m, d] = iso.split('-').map(Number);
  if (!y || !m || !d) return iso;
  return withYear ? `${d} ${MONTHS[m - 1]} ${y}` : `${d} ${MONTHS[m - 1]}`;
}

/* ── Fechas desde git ─────────────────────────────────────────────── */

let gitDates: Map<string, string> | null = null;

/** Última fecha de commit (`AAAA-MM-DD`) de cada archivo de material y de `public/`. */
function lastCommitDates(): Map<string, string> {
  if (gitDates) return gitDates;
  gitDates = new Map();
  try {
    const raw = execSync('git log --format=@%cs --name-only -- src/content/materials public', {
      encoding: 'utf8',
      cwd: process.cwd(),
      maxBuffer: 64 * 1024 * 1024,
    });
    let date = '';
    for (const line of raw.split('\n')) {
      if (line.startsWith('@')) date = line.slice(1);
      else if (line && !gitDates.has(line)) gitDates.set(line, date);
    }
  } catch {
    /* sin git: sin fechas */
  }
  return gitDates;
}

/** Fecha de un material: lo último que cambió, su JSON o su PDF. */
export function materialDate(m: Material): string | null {
  const dates = lastCommitDates();
  const json = dates.get(`src/content/materials/${m.id}.json`) ?? null;
  const pdf = 'pdf' in m.data ? (dates.get(`public/${m.data.pdf.replace(/^\//, '')}`) ?? null) : null;
  return [json, pdf].filter((d): d is string => Boolean(d)).sort().at(-1) ?? null;
}

/* ── Páginas de los PDF ───────────────────────────────────────────── */

const pageCache = new Map<string, number | null>();

/**
 * Páginas de un PDF de `public/`. pdfLaTeX guarda el árbol de páginas
 * dentro de flujos comprimidos, así que se descomprimen y se toma el
 * mayor `/Count`, que es el del nodo raíz. Si algo falla, `null`.
 */
export function pdfPages(pdf: string): number | null {
  if (pageCache.has(pdf)) return pageCache.get(pdf)!;
  let pages: number | null = null;
  try {
    const file = join(process.cwd(), 'public', pdf.replace(/^\//, ''));
    if (existsSync(file)) {
      const buf = readFileSync(file);
      const texts = [buf.toString('latin1')];
      let from = 0;
      for (;;) {
        const s = buf.indexOf('stream', from, 'latin1');
        if (s < 0) break;
        let start = s + 6;
        if (buf[start] === 0x0d) start++;
        if (buf[start] === 0x0a) start++;
        const e = buf.indexOf('endstream', start, 'latin1');
        if (e < 0) break;
        try {
          texts.push(inflateSync(buf.subarray(start, e)).toString('latin1'));
        } catch {
          /* flujo no comprimido o imagen: se ignora */
        }
        from = e + 9;
      }
      let max = 0;
      for (const t of texts) {
        for (const m of t.matchAll(/\/Type\s*\/Pages\b[^>]*?\/Count\s+(\d+)|\/Count\s+(\d+)[^>]*?\/Type\s*\/Pages\b/g)) {
          max = Math.max(max, Number(m[1] ?? m[2]));
        }
      }
      pages = max || null;
    }
  } catch {
    pages = null;
  }
  pageCache.set(pdf, pages);
  return pages;
}

/* ── Material ─────────────────────────────────────────────────────── */

export const KIND: Record<string, string> = {
  test: 'test',
  vf: 'verdadero o falso',
  reveal: 'preguntas abiertas',
  flashcards: 'flashcards',
  glosario: 'glosario',
  apuntes: 'pdf',
  examen: 'pdf',
  guia: 'guía',
};

const UNIT: Record<string, [string, string]> = {
  test: ['pregunta', 'preguntas'],
  vf: ['afirmación', 'afirmaciones'],
  reveal: ['pregunta', 'preguntas'],
  flashcards: ['tarjeta', 'tarjetas'],
  glosario: ['término', 'términos'],
};

export const itemsOf = (m: Material) => ('items' in m.data ? m.data.items.length : 0);

/** Cifra y etiqueta corta de un material: `130` + `preguntas`, `24` + `págs.`. */
export function materialFigure(m: Material): { n: string; label: string } {
  const t = m.data.type;
  if ('items' in m.data) {
    const n = itemsOf(m);
    const [one, many] = UNIT[t] ?? ['elemento', 'elementos'];
    return { n: es(n), label: n === 1 ? one : many };
  }
  if ('pdf' in m.data) {
    const p = pdfPages(m.data.pdf);
    return p ? { n: String(p), label: 'págs.' } : { n: 'pdf', label: '' };
  }
  return { n: '', label: KIND[t] ?? t };
}

/** Meta del índice: `test, 130 preguntas`, `pdf, 24 págs.`, `guía`. */
export function materialMeta(m: Material): string {
  const f = materialFigure(m);
  const kind = KIND[m.data.type] ?? m.data.type;
  if (!f.n) return kind;
  if (f.n === 'pdf') return 'pdf';
  return `${kind}, ${f.n} ${f.label}`;
}

/* ── Asignaturas ──────────────────────────────────────────────────── */

export type SubjectStats = {
  questions: number;
  cards: number;
  pdfs: number;
  guides: number;
  /** Última subida de cualquiera de sus materiales, `AAAA-MM-DD`. */
  updated: string | null;
  /** Su material más reciente, para «última subida». */
  latest: Material | null;
};

let materialsCache: Material[] | null = null;
export async function visibleMaterials(): Promise<Material[]> {
  materialsCache ??= (await getCollection('materials')).filter((m) => !m.data.hidden);
  return materialsCache;
}

export function statsFor(subjectId: string, all: Material[]): SubjectStats {
  const mine = all.filter((m) => m.data.subject.id === subjectId);
  const sum = (types: string[]) =>
    mine.filter((m) => types.includes(m.data.type)).reduce((n, m) => n + itemsOf(m), 0);
  let latest: Material | null = null;
  let updated: string | null = null;
  for (const m of mine) {
    const d = materialDate(m);
    if (d && (!updated || d > updated)) {
      updated = d;
      latest = m;
    }
  }
  return {
    questions: sum(QUESTION_TYPES),
    cards: sum(CARD_TYPES),
    pdfs: mine.filter((m) => 'pdf' in m.data).length,
    guides: mine.filter((m) => m.data.type === 'guia').length,
    updated,
    latest,
  };
}

/** Ficha técnica de una asignatura: pares cifra/etiqueta, solo lo que hay. */
export function specRows(s: SubjectStats, declared: string[]): [string, string][] {
  const rows: [string, string][] = [];
  if (s.questions) rows.push([es(s.questions), 'preguntas']);
  if (s.cards) rows.push([es(s.cards), 'fichas']);
  if (s.pdfs) rows.push([String(s.pdfs), 'pdf']);
  if (s.guides) rows.push([String(s.guides), s.guides > 1 ? 'guías' : 'guía']);
  if (!rows.length) for (const k of declared) rows.push(['', KIND[k] ?? k]);
  return rows;
}

/** ¿Lleva pegatina de «nuevo»? Devuelve la fecha corta o `null`. */
export function newSticker(updated: string | null, now = new Date()): string | null {
  if (!updated) return null;
  const days = (now.getTime() - new Date(`${updated}T12:00:00Z`).getTime()) / 86_400_000;
  return days <= NEW_DAYS ? fmtDate(updated, false) : null;
}

export const QUESTION_KINDS = QUESTION_TYPES;
export const CARD_KINDS = CARD_TYPES;

/* ── Fichas ───────────────────────────────────────────────────────── */

export interface TileData {
  code: string;
  title: string;
  href: string;
  external?: boolean;
  deg: string;
  degLabel: string;
  sem: number;
  spec: [string, string][];
  sticker?: string | null;
  planned?: boolean;
  /** Para los filtros de las páginas de grado, curso y cuatrimestre. */
  year: number;
  materials: string[];
}

/** Datos de la ficha de una asignatura, con o sin material. */
export function tileFor(s: Subject, all: Material[], degreeName: string, now = new Date()): TileData {
  const url = subjectUrl(s);
  const st = statsFor(s.id, all);
  const deg = s.data.degree.id;
  return {
    code: subjectSigla(s),
    title: s.data.title,
    href: url ?? contributeUrl(s, degreeName),
    external: Boolean(s.data.external),
    deg,
    degLabel: deg === 'informatica' ? 'inf' : deg,
    sem: s.data.semester,
    spec: url ? specRows(st, s.data.materials) : [['', 'sin material'], ['', 'pídela o apórtala']],
    sticker: url ? newSticker(st.updated, now) : null,
    planned: !url,
    year: s.data.year,
    materials: s.data.materials,
  };
}

/**
 * Pasa a minúsculas un texto de interfaz respetando las palabras que mezclan
 * minúsculas y mayúsculas a propósito («generadosIA», «repasaYA»).
 */
export function lowerUi(s: string): string {
  return s
    .split(/(\s+)/)
    .map((w) => (/[a-záéíóúñ][A-ZÁÉÍÓÚÑ]/.test(w) ? w : w.toLowerCase()))
    .join('');
}
