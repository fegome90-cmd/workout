import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from './App';

describe('App shell', () => {
  it('renders named layout regions and allows debug mode inspection', async () => {
    const user = userEvent.setup();
    const { container } = render(<App />);

    expect(screen.getByRole('navigation', { name: /primary/i })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /dashboard/i })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /workout/i })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: /dashboard/i })).toBeInTheDocument();
    expect(container.querySelector('[data-layout="topbar"]')).not.toBeNull();
    expect(container.querySelector('[data-layout="hero"]')).not.toBeNull();
    expect(container.querySelector('[data-layout="controls"]')).not.toBeNull();
    expect(container.querySelector('[data-layout="main"]')).not.toBeNull();
    expect(container.querySelector('[data-layout="aside"]')).not.toBeNull();
    expect(container.querySelector('[data-layout="support"]')).not.toBeNull();

    await user.click(screen.getByRole('button', { name: /toggle layout debug/i }));

    expect(container.querySelector('[data-debug-layout="true"]')).not.toBeNull();
    expect(screen.getByText(/layout debug on/i)).toBeInTheDocument();

    await user.click(screen.getByRole('link', { name: /workout/i }));

    expect(screen.getByRole('heading', { name: /today's flow/i })).toBeInTheDocument();
    expect(screen.getByText(/selected day/i)).toBeInTheDocument();
  });
});
