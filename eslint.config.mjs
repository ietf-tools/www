import js from '@eslint/js';
import eslintConfigPrettier from 'eslint-config-prettier/flat';
import globals from 'globals';
import tseslint from 'typescript-eslint';

export default tseslint.config(
    {
        ignores: ['ietf/static/', 'static/', 'media/', 'node_modules/'],
    },
    js.configs.recommended,
    tseslint.configs.recommended,
    {
        // Front-end code bundled by webpack
        files: ['ietf/static_src/**/*.js'],
        languageOptions: {
            globals: { ...globals.browser, ...globals.jquery },
        },
    },
    {
        // Node.js scripts
        files: ['accessibility-tests/**/*.ts', 'webpack.*.js'],
        languageOptions: {
            globals: globals.node,
        },
    },
    {
        // CommonJS build configuration
        files: ['webpack.*.js'],
        rules: {
            '@typescript-eslint/no-require-imports': 'off',
        },
    },
    // Turn off rules that conflict with Prettier
    eslintConfigPrettier,
);
