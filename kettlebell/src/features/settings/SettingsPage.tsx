import { SectionCard } from '../../shared/components/SectionCard';

const settingsGroups = [
  { title: 'Units', text: 'kg / lb, reloj 24h y formato de duraciones.' },
  { title: 'Profile', text: 'Peso corporal, equipamiento disponible y limites de carga.' },
  { title: 'Integrations', text: 'Punto futuro para backend, auth y sync de dispositivos.' },
];

export function SettingsPage() {
  return (
    <div className="page-grid">
      <SectionCard eyebrow="Settings" title="System preferences">
        <div className="settings-grid">
          {settingsGroups.map((group, index) => (
            <article className="micro-card" key={group.title}>
              <span
                className="surface-tag"
                style={{
                  '--tone':
                    index === 0 ? 'var(--cyan)' : index === 1 ? 'var(--yellow)' : 'var(--orange)',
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
