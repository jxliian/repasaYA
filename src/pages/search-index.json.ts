import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { degreeSlug, materialPath, subjectSigla, subjectSlug, subjectUrl } from '../lib/routes';
import { materialMeta } from '../lib/catalog';

/**
 * Índice de búsqueda global, generado en build.
 *
 * Se sirve como archivo estático y el buscador lo pide la PRIMERA vez que
 * el usuario enfoca la caja. Lleva las asignaturas del plan entero (con y
 * sin material) y cada material publicado, para poder buscar «kit t2.2» o
 * «flashcards de dirección financiera» y caer directo en él.
 */

/** Etiquetas que entiende Zero (`RepasaBot.astro`): no cambiarlas sin tocarlo. */
const ZERO_LABEL: Record<string, string> = {
  test: 'Tipo test',
  vf: 'V/F',
  reveal: 'Quiz',
  flashcards: 'Flashcards',
  glosario: 'Glosario',
  apuntes: 'Apuntes',
  examen: 'Exámenes',
};

const MATERIAL_LABEL: Record<string, string> = {
  test: 'test',
  vf: 'verdadero o falso',
  reveal: 'preguntas abiertas',
  flashcards: 'flashcards',
  glosario: 'glosario',
  apuntes: 'apuntes pdf',
  examen: 'exámenes pdf',
  guia: 'guía',
};

/** Quita tildes y baja a minúsculas: "Economía" y "economia" deben empatar. */
function normalize(s: string): string {
  return s
    .toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '');
}

export const GET: APIRoute = async () => {
  const subjects = await getCollection('subjects');
  const degrees = await getCollection('degrees');
  const materials = (await getCollection('materials')).filter((m) => !m.data.hidden);
  const degreeById = new Map(degrees.map((d) => [d.id, d.data]));
  const subjectById = new Map(subjects.map((s) => [s.id, s]));

  const subjectItems = subjects
    .sort(
      (a, b) =>
        a.data.year - b.data.year ||
        a.data.semester - b.data.semester ||
        a.data.title.localeCompare(b.data.title, 'es')
    )
    .map((entry) => {
      const dSlug = degreeSlug(entry);
      const degree = degreeById.get(dSlug);
      const url = subjectUrl(entry);
      return {
        kind: 'subject' as const,
        slug: subjectSlug(entry),
        code: subjectSigla(entry),
        title: entry.data.title,
        degree: dSlug,
        degreeShort: degree?.short ?? dSlug,
        year: entry.data.year,
        semester: entry.data.semester,
        available: url !== null,
        // Las que aún no tienen material van sin URL: el buscador compone
        // el enlace al issue en cliente.
        url: url ?? '',
        external: Boolean(entry.data.external),
        meta: entry.data.materials.map((m) => MATERIAL_LABEL[m] ?? m).join(', '),
        materialLabels: entry.data.materials.map((m) => ZERO_LABEL[m] ?? m),
        haystack: normalize(
          [
            entry.data.title,
            subjectSlug(entry),
            subjectSigla(entry),
            degree?.short ?? '',
            degree?.name ?? '',
            entry.data.description ?? '',
            `${entry.data.year}º`,
            ...entry.data.materials.map((m) => MATERIAL_LABEL[m] ?? m),
          ].join(' ')
        ),
      };
    });

  const materialItems = materials.flatMap((m) => {
    const s = subjectById.get(m.data.subject.id);
    if (!s || s.data.status !== 'available' || s.data.external) return [];
    const dSlug = degreeSlug(s);
    const key = m.id.split('/').pop()!;
    const url =
      'href' in m.data ? m.data.href : materialPath(dSlug, s.data.year, s.data.semester, subjectSlug(s), key);
    return [
      {
        kind: 'material' as const,
        code: subjectSigla(s),
        title: m.data.title,
        degree: dSlug,
        degreeShort: degreeById.get(dSlug)?.short ?? dSlug,
        year: s.data.year,
        semester: s.data.semester,
        available: true,
        url,
        external: false,
        meta: materialMeta(m),
        haystack: normalize(
          [m.data.title, m.data.description ?? '', s.data.title, subjectSigla(s), MATERIAL_LABEL[m.data.type] ?? ''].join(' ')
        ),
      },
    ];
  });

  return new Response(JSON.stringify({ items: [...subjectItems, ...materialItems] }), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
