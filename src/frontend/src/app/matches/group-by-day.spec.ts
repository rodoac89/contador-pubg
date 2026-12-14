import { groupByDate } from './group-by-day';

describe('agrupar partidas por día', () => {
  it('junta el mismo día local y deja sola una fecha ilegible', () => {
    const groups = groupByDate([
      { id: 'a', createdAt: '2024-06-03T18:30:00' },
      { id: 'b', createdAt: '2024-06-03T10:00:00' },
      { id: 'c', createdAt: '2024-05-01T15:00:00' },
      { id: 'd', createdAt: 'no-es-fecha' },
    ]);

    expect(groups.map((group) => group.matches.map((match) => match.id))).toEqual([
      ['a', 'b'],
      ['c'],
      ['d'],
    ]);
    expect(groups[0].key).toBe('2024-06-03');
    expect(groups[0].label.toLowerCase()).toContain('junio');
    expect(groups[2].key).toBe('no-es-fecha');
    expect(groups[2].label).toBe('no-es-fecha');
  });
});
