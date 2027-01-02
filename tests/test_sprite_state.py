#!/usr/bin/env python3
"""Run the Android encoder and JS decoder together. Requires a JDK and Node."""
import json
import re
import subprocess
import tempfile
from pathlib import Path
from test_linear_damping import ROOT, method

proxy = 'android/src/ti/game/SpriteProxy.java'
source = (ROOT / proxy).read_text()
encoder = method(proxy, 'public Object _readStateValues(')
flags = re.findall(r'private static final int STATE_\w+ = .*?;', source)

# Give every getter a distinct value, including the boolean getters one at a time.
# Record the getters actually invoked so there is no third list of field names.
getters = []
booleans = 0
for index, name in enumerate(re.findall(r'get(\w+)\(\)', encoder), 1):
    key = name[0].lower() + name[1:]
    boolean = 'boolean get' + name + '()' in source
    kind = 'boolean' if boolean else 'double'
    if boolean:
        booleans += 1
    value = f'active == {booleans}' if boolean else f'-{index}.25'
    getters.append(f'{kind} get{name}() {{ {kind} v = {value}; expected.put("{key}", v); return v; }}')

fixture = """
import java.util.*;
class Check {
  Check sprite = this;
  Set<String> solidWith;
  boolean usesThrust, carMode;
  Object gearSpeeds, dynamics;
  Map<String, Object> expected = new TreeMap<>();
  int active;
  public static void main(String[] args) {
    Check c = new Check();
    for (int mask = 0; mask < 32; mask++) {
      c.usesThrust = (mask & 1) != 0;
      c.solidWith = (mask & 2) != 0 ? Set.of("wall") : null;
      c.carMode = (mask & 4) != 0;
      c.gearSpeeds = (mask & 8) != 0 ? c : null;
      c.dynamics = (mask & 16) != 0 ? c : null;
      for (c.active = 0; c.active <= COUNT; c.active++) {
        c.expected.clear();
        double[] values = (double[]) c._readStateValues();
        if (values.length != c.expected.size() + 1) throw new AssertionError("array length");
        System.out.println(c.expected + "|" + Arrays.toString(values));
      }
    }
  }
""".replace('COUNT', str(booleans))
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'Check.java'
    path.write_text('\n'.join([fixture, *flags, *getters, encoder, '}']))
    rows = subprocess.check_output(['java', path], text=True).splitlines()

decoder = """
const fs = require('node:fs');
class Sprite {}
const code = fs.readFileSync('android/Resources/ti.game.bootstrap.js', 'utf8');
require('node:vm').runInNewContext(code, { require: () => ({ Sprite }) });
const sprite = new Sprite();
for (const values of JSON.parse(fs.readFileSync(0, 'utf8'))) {
  sprite._readStateValues = () => values;
  console.log(JSON.stringify(sprite.readState()));
}
"""
data = [json.loads(row.split('|')[1]) for row in rows]
results = subprocess.check_output(['node', '-e', decoder], cwd=ROOT, text=True,
                                  input=json.dumps(data)).splitlines()
assert len(results) == len(rows) == 32 * (booleans + 1)
for row, result in zip(rows, results):
    expected = json.loads(re.sub(r'(\w+)=', r'"\1":', row.split('|')[0]))
    state = json.loads(result)
    assert expected == state, (expected, state)
    for key, value in expected.items():
        assert type(state[key]) is type(value), (key, state[key], value)
print('Android sprite state passed', len(rows), 'checks')
