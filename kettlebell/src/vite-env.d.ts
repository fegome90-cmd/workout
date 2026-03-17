/// <reference types="vite/client" />

import type { Properties } from 'csstype';

declare module 'react' {
  interface CSSProperties extends Properties<string | number> {
    [key: `--${string}`]: string | number | undefined;
  }
}
