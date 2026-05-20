export type UserRole = 'admin' | 'lawyer' | 'staff';

export interface User {
  id: number;
  email: string;
  role: UserRole;
  firm_id: number;
  is_verified: boolean;
}

