import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { markers } from './beat-grid.mjs';

const cli = fileURLToPath(new URL('./beat-grid.mjs', import.meta.url));
test('120 BPM at 30 fps yields one beat every 15 frames', () => {
  assert.deepEqual([...markers(['120', '30', '1'])], [
    [1, 1, '0', '0'], [1, 2, '500', '15'], [1, 3, '1000', '30'], [1, 4, '1500', '45'],
  ]);
});
test('honours pickup offset and three-beat bars', () => {
  const rows = [...markers(['120', '30', '2', '3', '250'])];
  assert.deepEqual(rows[0], [1, 1, '250', '8']);
  assert.deepEqual(rows[3], [2, 1, '1750', '53']);
  assert.equal(rows.length, 6);
});
test('fractional FPS uses its exact decimal value without accumulating drift', () => {
  const rows = [...markers(['120', '29.97', '1000'])];
  assert.deepEqual(rows.at(-1), [1000, 4, '1999500', '59925']);
});
test('frame and displayed milliseconds round independently', () => {
  assert.deepEqual([...markers(['120', '30', '1', '1', '16.5'])][0], [1, 1, '17', '0']);
});
test('allows fractional BPM', () => {
  assert.deepEqual([...markers(['120.5', '30', '1'])][1], [1, 2, '498', '15']);
});
test('rejects invalid numbers and counts', () => {
  for (const args of [
    [], ['0','30','1'], ['120','1e2','1'], ['120','30','0'],
    ['120','30','1','17'], ['120','30','1','4','-1'], ['120.0001','30','1'],
  ]) assert.throws(() => [...markers(args)]);
});
test('CLI emits valid CSV', () => {
  const r = spawnSync(process.execPath, [cli,'120','30','1','2'], {encoding:'utf8'});
  assert.equal(r.status, 0, r.stderr);
  assert.equal(r.stdout, 'bar,beat,time_ms,frame\n1,1,0,0\n1,2,500,15\n');
});
test('CLI rejects a bad request before emitting a header', () => {
  const r = spawnSync(process.execPath, [cli,'120','no','1'], {encoding:'utf8'});
  assert.equal(r.status, 1);
  assert.equal(r.stdout, '');
  assert.match(r.stderr, /FPS/);
});
