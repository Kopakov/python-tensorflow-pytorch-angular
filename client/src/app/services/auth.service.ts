import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable, throwError } from 'rxjs';
import { map, catchError, tap } from 'rxjs/operators';
import { ApiService } from './api.service';
import { User, LoginRequest, RegisterRequest, AuthResponse } from '../models/user.model';
import { Router } from '@angular/router';

@Injectable({
  providedIn: 'root'
})
export class AuthService {
  private currentUserSubject = new BehaviorSubject<User | null>(null);
  private isAuthenticatedSubject = new BehaviorSubject<boolean>(false);
  private tokenSubject = new BehaviorSubject<string | null>(null);

  public currentUser$ = this.currentUserSubject.asObservable();
  public isAuthenticated$ = this.isAuthenticatedSubject.asObservable();
  public token$ = this.tokenSubject.asObservable();

  constructor(
    private apiService: ApiService,
    private router: Router
  ) {
    this.initializeAuth();
  }

  private initializeAuth(): void {
    const token = localStorage.getItem('auth_token');
    const user = localStorage.getItem('current_user');

    if (token && user) {
      try {
        const parsedUser = JSON.parse(user);
        this.tokenSubject.next(token);
        this.currentUserSubject.next(parsedUser);
        this.isAuthenticatedSubject.next(true);
      } catch (error) {
        this.clearAuthData();
      }
    }
  }

  login(credentials: LoginRequest): Observable<AuthResponse> {
    return this.apiService.postPublic<AuthResponse>('/auth/login', credentials)
      .pipe(
        map(response => response.data),
        tap(authResponse => {
          this.setAuthData(authResponse);
        }),
        catchError(error => {
          console.error('Login error:', error);
          return throwError(() => error);
        })
      );
  }

  register(userData: RegisterRequest): Observable<AuthResponse> {
    return this.apiService.postPublic<AuthResponse>('/auth/register', userData)
      .pipe(
        map(response => response.data),
        tap(authResponse => {
          this.setAuthData(authResponse);
        }),
        catchError(error => {
          console.error('Registration error:', error);
          return throwError(() => error);
        })
      );
  }

  logout(): Observable<any> {
    return this.apiService.post('/auth/logout', {})
      .pipe(
        tap(() => {
          this.clearAuthData();
          this.router.navigate(['/login']);
        }),
        catchError(error => {
          // Even if logout fails on server, clear local data
          this.clearAuthData();
          this.router.navigate(['/login']);
          return throwError(() => error);
        })
      );
  }

  refreshToken(): Observable<AuthResponse> {
    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) {
      return throwError(() => new Error('No refresh token available'));
    }

    return this.apiService.postPublic<AuthResponse>('/auth/refresh', {
      refreshToken
    }).pipe(
      map(response => response.data),
      tap(authResponse => {
        this.setAuthData(authResponse);
      }),
      catchError(error => {
        this.clearAuthData();
        this.router.navigate(['/login']);
        return throwError(() => error);
      })
    );
  }

  forgotPassword(email: string): Observable<any> {
    return this.apiService.postPublic('/auth/forgot-password', { email })
      .pipe(
        map(response => response.data),
        catchError(error => {
          console.error('Forgot password error:', error);
          return throwError(() => error);
        })
      );
  }

  resetPassword(token: string, newPassword: string): Observable<any> {
    return this.apiService.postPublic('/auth/reset-password', {
      token,
      password: newPassword
    }).pipe(
      map(response => response.data),
      catchError(error => {
        console.error('Reset password error:', error);
        return throwError(() => error);
      })
    );
  }

  verifyEmail(token: string): Observable<any> {
    return this.apiService.postPublic('/auth/verify-email', { token })
      .pipe(
        map(response => response.data),
        catchError(error => {
          console.error('Email verification error:', error);
          return throwError(() => error);
        })
      );
  }

  resendVerificationEmail(): Observable<any> {
    return this.apiService.post('/auth/resend-verification', {})
      .pipe(
        map(response => response.data),
        catchError(error => {
          console.error('Resend verification error:', error);
          return throwError(() => error);
        })
      );
  }

  getCurrentUser(): User | null {
    return this.currentUserSubject.value;
  }

  isAuthenticated(): boolean {
    return this.isAuthenticatedSubject.value;
  }

  getToken(): string | null {
    return this.tokenSubject.value;
  }

  hasRole(role: string): boolean {
    const user = this.getCurrentUser();
    return user ? user.role === role : false;
  }

  hasAnyRole(roles: string[]): boolean {
    const user = this.getCurrentUser();
    return user ? roles.includes(user.role) : false;
  }

  updateProfile(userData: Partial<User>): Observable<User> {
    return this.apiService.put<User>('/auth/profile', userData)
      .pipe(
        map(response => response.data),
        tap(updatedUser => {
          this.currentUserSubject.next(updatedUser);
          localStorage.setItem('current_user', JSON.stringify(updatedUser));
        }),
        catchError(error => {
          console.error('Update profile error:', error);
          return throwError(() => error);
        })
      );
  }

  changePassword(currentPassword: string, newPassword: string): Observable<any> {
    return this.apiService.post('/auth/change-password', {
      currentPassword,
      newPassword
    }).pipe(
      map(response => response.data),
      catchError(error => {
        console.error('Change password error:', error);
        return throwError(() => error);
      })
    );
  }

  deleteAccount(): Observable<any> {
    return this.apiService.delete('/auth/account')
      .pipe(
        tap(() => {
          this.clearAuthData();
          this.router.navigate(['/']);
        }),
        catchError(error => {
          console.error('Delete account error:', error);
          return throwError(() => error);
        })
      );
  }

  private setAuthData(authResponse: AuthResponse): void {
    localStorage.setItem('auth_token', authResponse.token);
    localStorage.setItem('refresh_token', authResponse.refreshToken);
    localStorage.setItem('current_user', JSON.stringify(authResponse.user));

    this.tokenSubject.next(authResponse.token);
    this.currentUserSubject.next(authResponse.user);
    this.isAuthenticatedSubject.next(true);
  }

  private clearAuthData(): void {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('current_user');

    this.tokenSubject.next(null);
    this.currentUserSubject.next(null);
    this.isAuthenticatedSubject.next(false);
  }

  // Check if token is expired
  isTokenExpired(): boolean {
    const token = this.getToken();
    if (!token) return true;

    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      const currentTime = Date.now() / 1000;
      return payload.exp < currentTime;
    } catch (error) {
      return true;
    }
  }

  // Auto-refresh token if needed
  checkAndRefreshToken(): Observable<boolean> {
    if (this.isTokenExpired()) {
      return this.refreshToken().pipe(
        map(() => true),
        catchError(() => {
          this.clearAuthData();
          this.router.navigate(['/login']);
          return throwError(() => new Error('Token refresh failed'));
        })
      );
    }
    return new Observable(observer => observer.next(true));
  }
}
