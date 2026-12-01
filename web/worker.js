// One worker per build: ending it gives the memory back.
import bannertool from './wasm/bannertool.mjs';
import makerom from './wasm/makerom.mjs';
import { packageTitle } from './core/package.js';

onmessage = async ({ data }) => {
  try {
    const cia = await packageTitle({ bannertool, makerom }, data);
    postMessage({ cia }, [cia.buffer]);
  } catch (error) {
    postMessage({ error: String(error.message ?? error) });
  }
};
