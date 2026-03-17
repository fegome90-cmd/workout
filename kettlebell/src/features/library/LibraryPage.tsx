import { SectionCard } from '../../shared/components/SectionCard';

const libraryGroups = [
  {
    title: 'Complexes',
    text: 'Everest, Tyler W, long cycle variations y finishers reutilizables.',
  },
  { title: 'Prep', text: 'Warmups, resets, movilidad y activaciones guardadas por objetivo.' },
  {
    title: 'Strength',
    text: 'Patrones base, progresiones y reemplazos por equipamiento disponible.',
  },
];

export function LibraryPage() {
  return (
    <div className="page-grid">
      <SectionCard eyebrow="Library" title="Movement bank">
        <div className="library-grid">
          {libraryGroups.map((group, index) => (
            <article className="micro-card" key={group.title}>
              <span
                className="surface-tag"
                style={{
                  '--tone':
                    index === 0 ? 'var(--yellow)' : index === 1 ? 'var(--cyan)' : 'var(--orange)',
                }}
              >
                {group.title}
              </span>
              <h3>{group.title}</h3>
              <p>{group.text}</p>
            </article>
          ))}
        </div>
      </SectionCard>
    </div>
  );
}
