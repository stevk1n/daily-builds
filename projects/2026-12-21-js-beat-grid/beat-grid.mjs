import { once } from 'node:events';
import { pathToFileURL } from 'node:url';

const USAGE = 'Usage: node beat-grid.mjs BPM FPS BARS [BEATS_PER_BAR [OFFSET_MS]]';

function milli(input, name, maximum, allowZero = false) {
  if (!/^\d{1,8}(?:\.\d{1,3})?$/.test(input ?? '')) {
    throw new Error(name + ' must be a decimal with at most three fractional digits');
  }
  const [whole, fraction = ''] = input.split('.');
  const result = BigInt(whole) * 1000n + BigInt(fraction.padEnd(3, '0'));
  if (result > BigInt(maximum) * 1000n || (!allowZero && result === 0n)) {
    throw new Error(name + ' is out of range');
  }
  return result;
}

function count(input, name, maximum) {
  if (!/^\d{1,4}$/.test(input ?? '') || Number(input) < 1 || Number(input) > maximum) {
    throw new Error(name + ' must be a whole number from 1 to ' + maximum);
  }
  return Number(input);
}

function round(n, d) {
  return (2n * n + d) / (2n * d);
}

export function* markers(args) {
  if (args.length < 3 || args.length > 5) throw new Error(USAGE);
  const [tempo, rate, length, meter = '4', offset = '0'] = args;
  const bpm = milli(tempo, 'BPM', 1000);
  const fps = milli(rate, 'FPS', 1000);
  const bars = count(length, 'BARS', 1000);
  const beats = count(meter, 'BEATS_PER_BAR', 16);
  const start = milli(offset, 'OFFSET_MS', 86_400_000, true);
  for (let i = 0; i < bars * beats; i++) {
    // All beats are calculated from the origin. Do not accumulate rounded durations.
    const numerator = start * bpm + BigInt(i) * 60_000_000_000n;
    yield [1 + Math.floor(i / beats), 1 + i % beats,
      String(round(numerator, bpm * 1000n)),
      String(round(numerator * fps, bpm * 1_000_000_000n))];
  }
}

async function main(args) {
  const rows = markers(args);
  let next = rows.next(); // Validate the entire configuration before writing CSV.
  const write = async (line) => {
    if (!process.stdout.write(line + '\n')) await once(process.stdout, 'drain');
  };
  await write('bar,beat,time_ms,frame');
  while (!next.done) {
    await write(next.value.join(','));
    next = rows.next();
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  process.stdout.on('error', (err) => {
    if (err.code === 'EPIPE') process.exit(0);
    console.error(err.message);
    process.exit(1);
  });
  main(process.argv.slice(2)).catch((error) => {
    console.error(error.message);
    process.exitCode = 1;
  });
}
