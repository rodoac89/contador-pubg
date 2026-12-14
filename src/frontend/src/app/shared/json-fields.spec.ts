import { booleanField, numberField, textField, trueFlag } from './json-fields';

describe('campos JSON', () => {
  const row = { name: 'slyfoxcl', kills: 3, training: false, extra: 'no' };

  it('lee texto, número y booleano', () => {
    expect(textField(row, 'name')).toBe('slyfoxcl');
    expect(numberField(row, 'kills')).toBe(3);
    expect(booleanField(row, 'training')).toBe(false);
  });

  it('rechaza un tipo distinto', () => {
    expect(() => textField(row, 'kills')).toThrow(/kills/);
    expect(() => numberField(row, 'name')).toThrow(/name/);
    expect(() => numberField({ kills: Number.NaN }, 'kills')).toThrow(/kills/);
    expect(() => booleanField(row, 'extra')).toThrow(/extra/);
  });

  it('trueFlag solo acepta el booleano true', () => {
    expect(trueFlag({ training: true }, 'training')).toBe(true);
    expect(trueFlag({ training: false }, 'training')).toBe(false);
    expect(trueFlag({}, 'training')).toBe(false);
    expect(trueFlag({ training: 'true' }, 'training')).toBe(false);
  });
});
