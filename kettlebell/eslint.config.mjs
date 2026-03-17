import tseslint from 'typescript-eslint';

export default tseslint.config(
  // Enable strict-type-checked and strict configs for comprehensive type checking
  ...tseslint.configs['strict-type-checked'],
  ...tseslint.configs['stylistic-type-checked'],
  {
    languageOptions: {
      parserOptions: {
        project: './tsconfig.json',
        tsconfigRootDir: '.',
      },
    },
    rules: {
      // Type definitions - prefer type over interface
      '@typescript-eslint/consistent-type-definitions': ['error', 'type'],

      // Array types - use Array<T> not T[]
      '@typescript-eslint/array-type': [
        'error',
        { default: 'array', readonlyDefault: 'readonlyArray' },
      ],

      // No any - use unknown
      '@typescript-eslint/no-explicit-any': 'error',

      // Type assertions - warn instead of error (some are necessary)
      '@typescript-eslint/no-type-assertion': 'warn',

      // Non-null assertions - warn instead of error (sometimes necessary)
      '@typescript-eslint/no-non-null-assertion': 'warn',

      // Prefer @ts-expect-error over @ts-ignore
      '@typescript-eslint/ban-ts-comment': [
        'error',
        { 'ts-expect-error': 'allow-with-description', 'ts-ignore': 'off' },
      ],

      // Use import type for type-only imports
      '@typescript-eslint/consistent-type-imports': [
        'error',
        { prefer: 'type-imports', fixStyle: 'separate-type-imports' },
      ],

      // Enums - prefer const objects
      '@typescript-eslint/no-restricted-syntax': [
        'error',
        {
          selector: 'TSEnumDeclaration',
          message: 'Use const objects or type unions instead of enums',
        },
      ],

      // Naming conventions
      '@typescript-eslint/naming-convention': [
        'error',
        // Variables and functions - camelCase
        { selector: 'variable', format: ['camelCase', 'PascalCase'], leadingUnderscore: 'allow' },
        { selector: 'function', format: ['camelCase', 'PascalCase'] },
        // Types - PascalCase
        { selector: 'typeLike', format: ['PascalCase'] },
        // Constants - UPPER_CASE
        { selector: 'variable', modifiers: ['const'], format: ['UPPER_CASE', 'PascalCase'] },
        // Interfaces - no I prefix (use type instead)
        { selector: 'interface', format: ['PascalCase'] },
        // Generics - T prefix
        { selector: 'typeParameter', format: ['PascalCase'], prefix: ['T'] },
      ],

      // Return types on exports
      '@typescript-eslint/explicit-function-return-type': [
        'error',
        {
          allowExpressions: true,
          allowTypedFunctionExpressions: true,
          allowHigherOrderFunctions: true,
        },
      ],

      // No unused variables
      '@typescript-eslint/no-unused-vars': [
        'error',
        { argsIgnorePattern: '^_', varsIgnorePattern: '^_', caughtErrorsIgnorePattern: '^_' },
      ],

      // Require await for promises
      '@typescript-eslint/no-floating-promises': ['error', { ignoreVoid: true, ignoreIIFE: true }],

      // Prefer nullish coalescing
      '@typescript-eslint/prefer-nullish-coalescing': 'error',

      // No unnecessary optionals
      '@typescript-eslint/no-unnecessary-type-constraint': 'error',
    },
  },
  {
    // Ignore patterns
    ignores: [
      'preview/**',
      'dist/**',
      'node_modules/**',
      '*.config.mjs',
      '*.config.js',
      '*.config.ts',
    ],
  },
);
