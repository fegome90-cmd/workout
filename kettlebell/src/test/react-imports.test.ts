/// <reference types="vitest/config" />
/// <reference types="node" />
import { readFile, readdir } from 'node:fs/promises';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

interface Violation {
  file: string;
  line: number;
  pattern: string;
  message: string;
}

const SOURCE_DIR = join(import.meta.dirname, '..', '..', 'src');

const OUTDATED_PATTERNS = [
  {
    name: 'Default React import',
    regex: /^import\s+React\s+from\s+['"]react['"]/gm,
    message:
      'Use modern JSX transform (no React import needed) or use `import * as React from "react"` if React is needed',
  },
  {
    name: 'React.createElement usage',
    regex: /React\.createElement\s*\(/g,
    message: 'Prefer JSX syntax (<Component />) over React.createElement',
  },
];

async function getAllFiles(dir: string, extensions: string[]): Promise<string[]> {
  const files: string[] = [];
  const entries = await readdir(dir, { withFileTypes: true });

  for (const entry of entries) {
    const fullPath = join(dir, entry.name);
    if (entry.isDirectory() && !entry.name.startsWith('.') && entry.name !== 'node_modules') {
      files.push(...(await getAllFiles(fullPath, extensions)));
    } else if (entry.isFile() && extensions.some((ext) => entry.name.endsWith(ext))) {
      files.push(fullPath);
    }
  }

  return files;
}

async function checkFile(filePath: string): Promise<Violation[]> {
  const content = await readFile(filePath, 'utf-8');
  const violations: Violation[] = [];

  for (const pattern of OUTDATED_PATTERNS) {
    const regex = new RegExp(pattern.regex.source, pattern.regex.flags);
    let match: RegExpExecArray | null = regex.exec(content);

    while (match !== null) {
      const lineNumber = content.substring(0, match.index).split('\n').length;
      const relativePath = filePath.replace(`${join(import.meta.dirname, '..', '..')}/`, '');

      violations.push({
        file: relativePath,
        line: lineNumber,
        pattern: pattern.name,
        message: pattern.message,
      });
      match = regex.exec(content);
    }
  }

  return violations;
}

describe('React Import Best Practices', () => {
  it('should not use outdated React import patterns', async () => {
    const files = await getAllFiles(SOURCE_DIR, ['.ts', '.tsx', '.js', '.jsx']);
    const allViolations: Violation[] = [];

    for (const file of files) {
      const violations = await checkFile(file);
      allViolations.push(...violations);
    }

    if (allViolations.length > 0) {
      const details = allViolations
        .map((v) => `  ${v.file}:${v.line} - ${v.pattern}\n    ${v.message}`)
        .join('\n');
      throw new Error(`Found ${allViolations.length} outdated pattern(s):\n${details}`);
    }
  });

  it('should use JSX syntax instead of React.createElement', async () => {
    const files = await getAllFiles(SOURCE_DIR, ['.ts', '.tsx', '.js', '.jsx']);
    const createElementUsages: string[] = [];

    for (const file of files) {
      const content = await readFile(file, 'utf-8');
      const regex = /React\.createElement\s*\(/g;
      const matches = content.match(regex);

      if (matches) {
        const relativePath = file.replace(`${join(import.meta.dirname, '..', '..')}/`, '');
        createElementUsages.push(`${relativePath}: ${matches.length} occurrence(s)`);
      }
    }

    expect(createElementUsages).toEqual([]);
  });
});
