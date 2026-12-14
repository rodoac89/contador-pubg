import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';

import { needsAuth } from './auth-paths';
import { session } from './session';

/** Adjunta el token y, si expira, manda de vuelta a la entrada de administración. */
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = session.token();
  const authed =
    token && needsAuth(req.url)
      ? req.clone({ setHeaders: { Authorization: `Token ${token}` } })
      : req;

  return next(authed).pipe(
    catchError((error: unknown) => {
      if (error instanceof HttpErrorResponse && error.status === 401 && needsAuth(req.url)) {
        session.clear();
        void inject(Router).navigateByUrl('/admin/entrar');
      }
      return throwError(() => error);
    }),
  );
};
