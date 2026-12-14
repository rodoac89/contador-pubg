import { formatDamage, parsePlayerHistory, parseRecords, playerHistoryUrl } from './player-record';

const row = {
  player: 'Flex Clan',
  matches: 2,
  kills: 4,
  wins: 1,
  zoneDeaths: 1,
  score: 4,
  damage: 150.5,
};

describe('tabla e historial', () => {
  it('codifica el nick en la URL', () => {
    expect(playerHistoryUrl('Flex Clan')).toBe('/api/match/records/Flex%20Clan/');
  });

  it('formatea el daño en es-CL', () => {
    const format = new Intl.NumberFormat('es-CL', { maximumFractionDigits: 1 });
    expect(formatDamage(150.5)).toBe(format.format(150.5));
    expect(formatDamage(1000)).toBe(format.format(1000));
  });

  it('acepta una tabla completa y rechaza una fila rota', () => {
    expect(parseRecords([row])).toEqual([row]);
    expect(() => parseRecords({})).toThrow(/tabla/);
    expect(() => parseRecords([{ ...row, player: '' }])).toThrow(/Jugador/);
    expect(() => parseRecords([{ ...row, score: '4' }])).toThrow(/score/);
  });

  it('acepta el historial y exige la lista de partidas', () => {
    const history = parsePlayerHistory({
      player: 'Flex Clan',
      matches: [
        {
          matchId: 'abc',
          mapName: 'Erangel',
          createdAt: '2024-06-03T18:30:00Z',
          training: true,
          points: 9,
          zoneDeath: false,
          damage: 999,
        },
      ],
    });
    expect(history.matches[0].training).toBe(true);
    expect(history.matches[0].points).toBe(9);
    expect(() => parsePlayerHistory({ player: 'Flex Clan' })).toThrow(/partidas/);
  });
});
