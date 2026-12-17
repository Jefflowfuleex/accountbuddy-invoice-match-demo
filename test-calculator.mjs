// Run with Node 20+ from the repository root. No dependencies or network.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const read = p => readFileSync(p, 'utf8');
const html = read('calculator.html');
const source = html.split('<script>')[1].split('const byId')[0];
const {match,csv,money,sample} = vm.runInNewContext(source + '\n({match,csv,money,sample})');
const file = (text,name='test.csv') => ({name,text});
const header = sample.split('\n')[0];
const calc = rows => match([file(header + '\n' + rows)]);
const line = 'PO,P,P,A,2,1.01,SGD\nDO,D,P,A,1,,SGD\nINV,I,P,A,2,1.02,SGD';

for (const name of ['xero','sql','autocount','quickbooks']) {
  test(name + ' fixture with one missing delivery', () => {
    const data = match([file(read('samples/' + name + '.csv'))]);
    assert.equal(data.received,7000n);
    assert.equal(data.ordered,0n);
    assert.equal(data.complete,2);
    assert.equal(data.issues,2);
    assert.equal(data.lines[2][4],null);
    assert.equal(data.lines[2][6],'Missing DO');
  });
}
test('decimal rates and zero received', () => {
  assert.equal(calc(line).received,103n);
  assert.equal(calc(line).ordered,2n);
  assert.equal(calc(line.replace('1,,','0,,')).received,204n);
  assert.equal(calc(line.replace('1,,','3,,')).received,-99n);
  assert.equal(money(-100031n),'−1,000.31');
  assert.equal(money(null),'Unknown');
});
test('separate files, split deliveries, multiple invoices', () => {
  const lines = line.split('\n');
  const files = ['PO','DO','Invoice'].map((type,i) =>
    file(header.slice(5) + '\n' + lines[i].split(',').slice(1).join(','),type+'.csv'));
  assert.equal(match(files).received,103n);
  assert.equal(calc(line+'\nDO,D2,P,A,1,,SGD\nINV,I2,P,A,1,0.02,SGD').received,4n);
});
test('same document across items, conflicting duplicate blocked', () => {
  assert.equal(calc(line+'\n'+line.replaceAll(',A,',',B,')).received,206n);
  assert.throws(() => calc(line+'\nINV,I,P,A,2,9,SGD'),/Duplicate/);
  assert.throws(() => match([file(sample),file(sample)]),/Duplicate/);
});
test('BOM, CRLF, quoted comma, escaped quotes and newlines', () => {
  assert.equal(match([file('\uFEFF'+sample.replaceAll('\n','\r\n').replaceAll('TILE','"TILE, LARGE"'))]).received,7000n);
  assert.equal(csv('"a""b\nc",d')[0][0],'a"b\nc');
});
test('reject malformed, mixed or ambiguous input', () => {
  for (const bad of ['"','"a"b','=',line.replace('SGD','USD'),line.replace('1.01','1.001'),
    line.replace('P,A','P,=SUM()'),line.replace('1.01','-2'),line.replace('PO,P','PO,X')])
    assert.throws(() => calc(bad));
  assert.throws(() => match([file(sample.replace('Item','Qty'))]),/Ambiguous/);
  assert.throws(() => calc((line+'\n').repeat(3400)),/Too many/);
});
test('no application upload, external dependencies, persistence or HTML sinks', () => {
  assert.match(html,/connect-src 'none'/);
  assert.match(html,/form-action 'none'/);
  assert.doesNotMatch(html,/<form\b|<script\s|<link\b|<img\b|fetch\(|XMLHttpRequest|WebSocket|sendBeacon|innerHTML|indexedDB|localStorage|sessionStorage|@import/i);
  assert.equal((html.match(/https?:\/\//g)||[]).length,1);
  assert.ok(html.includes('href="https://accountbuddy.sg/?utm_source=github&utm_medium=readme&utm_campaign=ab-local-calc-1218#trial"'));
});
