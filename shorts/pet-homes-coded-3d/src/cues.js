// cues.js: every moment in the film comes from a spoken word. No other file holds a hard-coded second.
const norm = s => s.toLowerCase().replace(/[^a-z0-9']/g, '');
function W(si, word, occ = 1) {
  let c = 0;
  for (const w of VO[si].words) if (norm(w[0]) === word && ++c === occ) return Math.max(w[1], VO[si].start);
  throw new Error(`cue not found: sentence ${si} word "${word}"`);
}
const S0 = si => VO[si].start, SE = si => VO[si].end;

const CUE = {
  crabIn: W(0, 'crab'), sandIn: W(0, 'sand'), dishIn: W(0, 'dish'),
  night1: W(2, 'night'), climb: W(2, 'climbs'), walksOut: W(2, 'walks'), dayBack: S0(4),
  snap: W(4, 'snap'), lid: W(4, 'lid'), damp: W(5, 'damp'), tagLid: W(6, 'glass'),
  later1: S0(7), slow: W(7, 'slow'), gills: W(8, 'gills'), spray: W(9, 'spray'), gauge: W(9, 'humidity'),
  mist: W(10, 'mist'), seventy: W(10, 'seventy'), tagHygro: W(11, 'hygrometer'),
  frozen: W(12, 'frozen'), tropics: W(13, 'tropics'), heat: W(14, 'heat'), mat: W(14, 'mat'),
  warms: W(15, 'warms'), eighty: W(15, 'eighty'), cooler: W(15, 'cooler'), tagMat: W(16, 'heat'),
  scraping: W(17, 'scraping'), glass: W(17, 'glass'), bury: W(18, 'bury'), pour: W(19, 'pour'), coconut: W(19, 'coconut'),
  six: W(20, 'six'), wall: W(21, 'wall'), under: W(21, 'under'), tagSub: W(22, 'substrate'),
  months: S0(23), tight: W(23, 'tight'), borrow: W(24, 'borrow'), few: W(25, 'few'), sparesW: W(25, 'spare'), shellsW: W(25, 'shells'),
  pinches: W(26, 'pinches'), moves: W(26, 'moves'), size: W(26, 'size'), tagShells: W(27, 'spare'),
  everything: W(28, 'everything'), except: W(29, 'except'), night2: W(29, 'night'), alone: W(29, 'alone'),
  groups: W(30, 'groups'), second: W(31, 'second'), explore: W(32, 'explore'), sleep: W(32, 'sleep'), tagRoom: W(33, 'roommate'),
  gone: W(34, 'gone'), find: W(35, 'find'), pale: W(36, 'pale'), dead: W(37, 'dead'), scoop: W(37, 'scoop'),
  stop: W(38, 'stop'), rewind: W(38, 'rewind'), skin: W(39, 'skin'), buried: W(40, 'buried'), soft: W(40, 'soft'),
  surfaces: W(41, 'surfaces'), eats: W(41, 'eats'), vanishes: W(42, 'vanishes'), dont: W(42, "don't"), wait: W(43, 'wait'),
};
const END = CUE.wait + 1.05;
