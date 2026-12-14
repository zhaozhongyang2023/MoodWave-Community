import { readFileSync } from 'node:fs';
import { nodeResolve } from '@rollup/plugin-node-resolve';
import typescript from '@rollup/plugin-typescript';
import externalGlobals from 'rollup-plugin-external-globals';

export default {
  input: 'src/index.tsx',
  output: { file: 'dist/index.js', format: 'esm', exports: 'default' },
  external: ['@decky/manifest', 'react', 'react/jsx-runtime', '@decky/ui'],
  plugins: [
    typescript(),
    nodeResolve({ browser: true }),
    externalGlobals({'@decky/manifest': JSON.stringify(JSON.parse(readFileSync('plugin.json', 'utf8'))), react: 'SP_REACT', 'react/jsx-runtime': 'SP_JSX', '@decky/ui': 'DFL'})
  ]
};
