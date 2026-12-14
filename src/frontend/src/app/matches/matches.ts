import { HttpClient, httpResource } from '@angular/common/http';
import { Component, computed, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';

import { parseRecords, PlayerRecord } from '../player-record';
import { errorDetail, session } from '../session';
import { formatDateTime, formatTime as formatClock } from '../shared/dates';
import { booleanField, textField } from '../shared/json-fields';
import { StandingsTable } from '../standings/standings-table';
import { groupByDate } from './group-by-day';

export interface MatchBoard {
  matchId: string;
  mapName: string;
  createdAt: string;
  training: boolean;
  rows: PlayerRecord[];
}

/** Tablero público: una tabla por partida, agrupadas por día. */
@Component({
  selector: 'app-matches',
  imports: [RouterLink, StandingsTable],
  templateUrl: './matches.html',
  styleUrl: './matches.css',
})
export class Matches {
  private readonly http = inject(HttpClient);

  protected readonly signedIn = session.token() !== null;
  protected readonly confirming = signal<string | null>(null);
  protected readonly deleting = signal<string | null>(null);
  protected readonly actionError = signal('');

  protected readonly boards = httpResource<MatchBoard[]>(() => '/api/match/board/', {
    parse: parseBoards,
    defaultValue: [],
  });

  protected readonly days = computed(() => groupByDate(this.boards.value()));

  protected formatDate(value: string): string {
    return formatDateTime(value);
  }

  protected formatTime(value: string): string {
    return formatClock(value);
  }

  protected matchCount(count: number): string {
    return count === 1 ? '1 partida' : `${count} partidas`;
  }

  protected caption(match: MatchBoard): string {
    const when = this.formatDate(match.createdAt);
    const kind = match.training ? ', calentamiento' : '';
    return `${match.mapName} del ${when}${kind}`;
  }

  protected ask(matchId: string): void {
    this.actionError.set('');
    this.confirming.set(matchId);
  }

  protected cancel(): void {
    this.confirming.set(null);
  }

  protected discard(match: MatchBoard): void {
    this.deleting.set(match.matchId);
    this.actionError.set('');
    this.http.delete(`/api/match/${match.matchId}/`).subscribe({
      next: () => {
        this.confirming.set(null);
        this.deleting.set(null);
        this.boards.reload();
      },
      error: (error: unknown) => {
        this.deleting.set(null);
        this.actionError.set(errorDetail(error, 'No se pudo quitar la partida.'));
      },
    });
  }
}

function parseBoards(value: unknown): MatchBoard[] {
  if (!Array.isArray(value)) {
    throw new Error('La respuesta no es la lista de partidas.');
  }
  return value.map((entry) => {
    if (entry === null || typeof entry !== 'object') {
      throw new Error('Partida inválida.');
    }
    const row = entry as Record<string, unknown>;
    return {
      matchId: textField(row, 'matchId'),
      mapName: textField(row, 'mapName'),
      createdAt: textField(row, 'createdAt'),
      training: booleanField(row, 'training'),
      rows: parseRecords(row['rows']),
    };
  });
}
