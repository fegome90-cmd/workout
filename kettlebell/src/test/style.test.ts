/**
 * TypeScript Style Guide Tests
 *
 * These tests validate code style rules from the TypeScript Style Guide
 * that cannot be fully enforced by linters alone.
 *
 * Reference: https://mkosir.github.io/typescript-style-guide/
 */

import { readFile, readdir } from 'node:fs/promises';
import { join } from 'node:path';
import ts from 'typescript';
import { beforeAll, describe, expect, it } from 'vitest';

// Configuration: Source directories to check
const SOURCE_DIRS = ['src/features', 'src/shared', 'src/app', 'src/infrastructure'];

// Files to exclude from style checks
const EXCLUDE_PATTERNS = [
  /node_modules/,
  /\.test\.ts$/,
  /\.spec\.ts$/,
  /\.test\.tsx$/,
  /\.spec\.tsx$/,
  /mock/i,
  /__tests__/,
];

/**
 * Remove comments and string literals from code to avoid false positives
 */
function stripCommentsAndStrings(code: string): string {
  // Remove single-line comments
  let result = code.replace(/\/\/.*$/gm, '');
  // Remove multi-line comments
  result = result.replace(/\/\*[\s\S]*?\*\//g, '');
  // Remove string literals
  result = result.replace(/(["'`])(?:(?!\1)[^\\]|\\.)*\1/g, '""');
  // Remove template literals
  result = result.replace(/`[^`]*`/g, '""');
  return result;
}

function createSourceFile(path: string, content: string): ts.SourceFile {
  return ts.createSourceFile(path, content, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
}

function isTypePosition(node: ts.Node): boolean {
  let currentNode: ts.Node | undefined = node;

  while (currentNode?.parent) {
    currentNode = currentNode.parent;

    if (ts.isTypeNode(currentNode)) {
      return true;
    }

    if (
      ts.isExpressionWithTypeArguments(currentNode) ||
      ts.isHeritageClause(currentNode) ||
      ts.isTypeParameterDeclaration(currentNode)
    ) {
      return true;
    }

    if (
      ts.isParameter(currentNode) ||
      ts.isPropertyDeclaration(currentNode) ||
      ts.isPropertySignature(currentNode) ||
      ts.isVariableDeclaration(currentNode) ||
      ts.isFunctionDeclaration(currentNode) ||
      ts.isMethodDeclaration(currentNode)
    ) {
      return currentNode.type === node || currentNode.type?.pos === node.pos;
    }
  }

  return false;
}

function collectIdentifierUsages(
  sourceFile: ts.SourceFile,
  identifierName: string,
): Array<ts.Identifier> {
  const identifiers: Array<ts.Identifier> = [];

  function visit(node: ts.Node) {
    if (
      ts.isIdentifier(node) &&
      node.text === identifierName &&
      !ts.isImportSpecifier(node.parent)
    ) {
      identifiers.push(node);
    }

    ts.forEachChild(node, visit);
  }

  visit(sourceFile);
  return identifiers;
}

/**
 * Recursively get all TypeScript files in a directory
 */
async function getTypeScriptFiles(dir: string): Promise<string[]> {
  const files: string[] = [];

  try {
    const entries = await readdir(dir, { withFileTypes: true });

    for (const entry of entries) {
      const fullPath = join(dir, entry.name);

      // Skip excluded patterns
      if (EXCLUDE_PATTERNS.some((pattern) => pattern.test(fullPath))) {
        continue;
      }

      if (entry.isDirectory()) {
        const nestedFiles = await getTypeScriptFiles(fullPath);
        files.push(...nestedFiles);
      } else if (entry.name.endsWith('.ts') || entry.name.endsWith('.tsx')) {
        files.push(fullPath);
      }
    }
  } catch {
    // Directory might not exist, skip it
  }

  return files;
}

// === TEST CASES ===

describe('TypeScript Style Guide - Type Definitions', () => {
  let tsFiles: string[] = [];

  beforeAll(async () => {
    const allFiles: string[] = [];
    for (const dir of SOURCE_DIRS) {
      const fullPath = join(process.cwd(), dir);
      const files = await getTypeScriptFiles(fullPath);
      allFiles.push(...files);
    }
    tsFiles = allFiles;
  });

  it('should use type instead of interface', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const cleaned = stripCommentsAndStrings(content);

      // Find interface declarations
      const interfaces = cleaned.match(/^interface\s+\w+\s*\{/gm);
      if (interfaces && interfaces.length > 0) {
        violations.push(`${file}: Found ${interfaces.length} interface(s). Use type instead.`);
      }
    }

    if (violations.length > 0) {
      console.warn('Interface violations:', violations);
    }
  });

  it('should use Array<T> instead of T[]', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const cleaned = stripCommentsAndStrings(content);

      // Find array type annotations (but not Array<T>)
      const arrayTypes = cleaned.match(/:\s*\w+\[\](?!\s*<)/g);
      if (arrayTypes && arrayTypes.length > 0) {
        violations.push(`${file}: Found array notation. Use Array<T> instead.`);
      }
    }

    expect(violations).toHaveLength(0);
  });
});

describe('TypeScript Style Guide - Type Safety', () => {
  let tsFiles: string[] = [];

  beforeAll(async () => {
    const allFiles: string[] = [];
    for (const dir of SOURCE_DIRS) {
      const fullPath = join(process.cwd(), dir);
      const files = await getTypeScriptFiles(fullPath);
      allFiles.push(...files);
    }
    tsFiles = allFiles;
  });

  it('should not use any type', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const cleaned = stripCommentsAndStrings(content);

      // Find any type usage
      const anyTypes = cleaned.match(/:\s*any\b/g);
      if (anyTypes && anyTypes.length > 0) {
        violations.push(`${file}: Found "any" type (${anyTypes.length} occurrences)`);
      }
    }

    expect(violations).toHaveLength(0);
  });

  it('should use unknown instead of any for generic types', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const cleaned = stripCommentsAndStrings(content);

      // Check for Promise<any>, Map<any>, etc.
      const anyGenerics = cleaned.match(/<any>/g);
      if (anyGenerics && anyGenerics.length > 0) {
        violations.push(`${file}: Found <any> - use <unknown> instead`);
      }
    }

    if (violations.length > 0) {
      console.warn('Any generic violations:', violations);
    }
  });
});

describe('TypeScript Style Guide - Imports', () => {
  let tsFiles: string[] = [];

  beforeAll(async () => {
    const allFiles: string[] = [];
    for (const dir of SOURCE_DIRS) {
      const fullPath = join(process.cwd(), dir);
      const files = await getTypeScriptFiles(fullPath);
      allFiles.push(...files);
    }
    tsFiles = allFiles;
  });

  it('should use import type for type-only imports', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const sourceFile = createSourceFile(file, content);

      for (const statement of sourceFile.statements) {
        if (!ts.isImportDeclaration(statement) || !statement.importClause) {
          continue;
        }

        if (statement.importClause.isTypeOnly || !statement.importClause.namedBindings) {
          continue;
        }

        if (!ts.isNamedImports(statement.importClause.namedBindings)) {
          continue;
        }

        const typeOnlySpecifiers = statement.importClause.namedBindings.elements.filter(
          (specifier) => {
            if (specifier.isTypeOnly) {
              return false;
            }

            const localName = specifier.name.text;
            const usages = collectIdentifierUsages(sourceFile, localName).filter(
              (usage) => usage !== specifier.name,
            );

            return usages.length > 0 && usages.every((usage) => isTypePosition(usage));
          },
        );

        if (typeOnlySpecifiers.length > 0) {
          violations.push(
            `${file}: ${typeOnlySpecifiers.map((specifier) => specifier.name.text).join(', ')} should use "import type"`,
          );
        }
      }
    }

    expect(violations).toHaveLength(0);
  });
});

describe('TypeScript Style Guide - Naming Conventions', () => {
  let tsFiles: string[] = [];

  beforeAll(async () => {
    const allFiles: string[] = [];
    for (const dir of SOURCE_DIRS) {
      const fullPath = join(process.cwd(), dir);
      const files = await getTypeScriptFiles(fullPath);
      allFiles.push(...files);
    }
    tsFiles = allFiles;
  });

  it('should use proper naming for constants', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const cleaned = stripCommentsAndStrings(content);

      // Find const that should be UPPER_CASE or with as const
      const constMatches = cleaned.matchAll(/const\s+([a-z][a-z0-9]*)\s*=/g);
      for (const match of constMatches) {
        const constName = match[1];
        // Skip if it's already PascalCase (likely a component) or has as const
        if (constName === constName.toLowerCase() && !constName.includes('_')) {
          const hasAsConst = cleaned.includes(`const ${constName} =`);
          if (!hasAsConst) {
            violations.push(
              `${file}: Constant "${constName}" should be UPPER_CASE or use "as const"`,
            );
          }
        }
      }
    }

    if (violations.length > 0) {
      console.warn('Constant naming violations:', violations);
    }
  });
});

describe('TypeScript Style Guide - Functions', () => {
  let tsFiles: string[] = [];

  beforeAll(async () => {
    const allFiles: string[] = [];
    for (const dir of SOURCE_DIRS) {
      const fullPath = join(process.cwd(), dir);
      const files = await getTypeScriptFiles(fullPath);
      allFiles.push(...files);
    }
    tsFiles = allFiles;
  });

  it('should prefer single object arguments for functions with many parameters', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const cleaned = stripCommentsAndStrings(content);

      // Find functions with 4+ parameters
      const funcMatches = cleaned.matchAll(
        /(?:export\s+)?(?:async\s+)?function\s+(\w+)?\s*\(([^)]{20,})\)/g,
      );

      for (const match of funcMatches) {
        const params = match[2];
        const paramCount = params.split(',').length;

        if (paramCount >= 4) {
          // Skip if already using object destructuring
          if (!params.includes('{')) {
            violations.push(
              `${file}: Function has ${paramCount} parameters. Use single object argument.`,
            );
          }
        }
      }
    }

    if (violations.length > 0) {
      console.warn('Function parameter violations:', violations);
    }
  });
});

describe('TypeScript Style Guide - React Patterns', () => {
  let tsFiles: string[] = [];

  beforeAll(async () => {
    const allFiles: string[] = [];
    for (const dir of SOURCE_DIRS) {
      const fullPath = join(process.cwd(), dir);
      const files = await getTypeScriptFiles(fullPath);
      allFiles.push(...files);
    }
    tsFiles = allFiles;
  });

  it('should not use React.FC', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const cleaned = stripCommentsAndStrings(content);

      const reactFC = cleaned.match(/React\.(FC|FunctionComponent)/g);
      if (reactFC && reactFC.length > 0) {
        violations.push(`${file}: Found React.FC usage. Use function components with typed props.`);
      }
    }

    expect(violations).toHaveLength(0);
  });

  it('should use proper hook naming conventions', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');

      // Check for inconsistent hook setter naming
      const hookMatches = content.matchAll(/const\s+(\w+)\s*=\s*use\w+\(/g);
      for (const match of hookMatches) {
        const hookName = match[1];
        // Check if setter follows convention (e.g., setValue for useValue)
        if (hookName.startsWith('set') && !hookName.match(/^set[A-Z]/)) {
          violations.push(`${file}: Hook setter "${hookName}" should be "set${hookName.slice(3)}"`);
        }
      }
    }

    if (violations.length > 0) {
      console.warn('Hook naming violations:', violations);
    }
  });
});

describe('TypeScript Style Guide - Enums', () => {
  let tsFiles: string[] = [];

  beforeAll(async () => {
    const allFiles: string[] = [];
    for (const dir of SOURCE_DIRS) {
      const fullPath = join(process.cwd(), dir);
      const files = await getTypeScriptFiles(fullPath);
      allFiles.push(...files);
    }
    tsFiles = allFiles;
  });

  it('should prefer const objects over enums', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const cleaned = stripCommentsAndStrings(content);

      const enums = cleaned.match(/^enum\s+\w+/gm);
      if (enums && enums.length > 0) {
        violations.push(
          `${file}: Found ${enums.length} enum(s). Use const objects or type unions instead.`,
        );
      }
    }

    if (violations.length > 0) {
      console.warn('Enum violations:', violations);
    }
  });
});

describe('TypeScript Style Guide - Data Immutability', () => {
  let tsFiles: string[] = [];

  beforeAll(async () => {
    const allFiles: string[] = [];
    for (const dir of SOURCE_DIRS) {
      const fullPath = join(process.cwd(), dir);
      const files = await getTypeScriptFiles(fullPath);
      allFiles.push(...files);
    }
    tsFiles = allFiles;
  });

  it('should use ReadonlyArray for array parameters', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const cleaned = stripCommentsAndStrings(content);

      // Find array parameters that aren't readonly
      const arrayParams = cleaned.matchAll(/(?:\(|,\s*)(\w+):\s*(\w+)\[\](?!\s*<)/g);
      for (const match of arrayParams) {
        const paramName = match[1];
        const typeName = match[2];
        // Check if it's using ReadonlyArray instead
        if (!cleaned.includes(`ReadonlyArray<${typeName}>`)) {
          violations.push(
            `${file}: Parameter "${paramName}" should use ReadonlyArray<${typeName}>`,
          );
        }
      }
    }

    if (violations.length > 0) {
      console.warn('ReadonlyArray violations:', violations);
    }
  });

  it('should use const assertions for constant objects', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const cleaned = stripCommentsAndStrings(content);

      // Find const objects that don't have as const
      const constObjectMatches = cleaned.matchAll(/const\s+(\w+)\s*=\s*\{[^}]{10,}\}/g);
      for (const match of constObjectMatches) {
        const constName = match[1];
        // Check if it has as const
        const hasAsConst = cleaned.includes(`const ${constName} =`) && cleaned.includes('as const');
        if (!hasAsConst && constName === constName.toUpperCase()) {
          violations.push(
            `${file}: Constant "${constName}" should use "as const" for immutability`,
          );
        }
      }
    }

    if (violations.length > 0) {
      console.warn('Const assertion violations:', violations);
    }
  });
});

describe('TypeScript Style Guide - Boolean Flags', () => {
  let tsFiles: string[] = [];

  beforeAll(async () => {
    const allFiles: string[] = [];
    for (const dir of SOURCE_DIRS) {
      const fullPath = join(process.cwd(), dir);
      const files = await getTypeScriptFiles(fullPath);
      allFiles.push(...files);
    }
    tsFiles = allFiles;
  });

  it('should prefer discriminated unions over boolean flags', async () => {
    const violations: string[] = [];

    for (const file of tsFiles) {
      const content = await readFile(file, 'utf-8');
      const sourceFile = createSourceFile(file, content);
      const boolFlagNames: Array<string> = [];

      function visit(node: ts.Node) {
        const nodeWithType = node as ts.Node & { type?: ts.TypeNode };
        const nodeWithName = node as ts.Node & { name?: ts.Identifier };

        const isBooleanTypeNode = nodeWithType.type?.kind === ts.SyntaxKind.BooleanKeyword;
        const hasFlagName =
          nodeWithName.name !== undefined &&
          ts.isIdentifier(nodeWithName.name) &&
          /^(is|has|can|should)[A-Z]\w*$/.test(nodeWithName.name.text);

        if (isBooleanTypeNode && hasFlagName && ts.isPropertySignature(node)) {
          const name = nodeWithName.name;
          if (name) {
            boolFlagNames.push(name.text);
          }
        }

        ts.forEachChild(node, visit);
      }

      visit(sourceFile);

      if (boolFlagNames.length > 0) {
        violations.push(
          `${file}: boolean flags detected in type surface: ${boolFlagNames.join(', ')}`,
        );
      }
    }

    expect(violations).toHaveLength(0);
  });
});
