import type { PropsWithChildren, ReactNode } from 'react';

type SectionCardProps = PropsWithChildren<{
  eyebrow?: string;
  tag?: ReactNode;
  title: string;
}>;

export function SectionCard({ children, eyebrow, tag, title }: SectionCardProps) {
  return (
    <section className="section-card">
      <div className="section-head">
        <div>
          {eyebrow ? <span className="section-kicker">{eyebrow}</span> : null}
          <h3 className="section-heading">{title}</h3>
        </div>
        {tag}
      </div>
      {children}
    </section>
  );
}
