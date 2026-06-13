export interface CustomerOut {
  id: number;
  name: string;
  email: string | null;
  phone: string | null;
  gstin: string | null;
  billing_address: string | null;
  created_at: string;
}

export interface CustomerCreate {
  name: string;
  email?: string | null;
  phone?: string | null;
  gstin?: string | null;
  billing_address?: string | null;
}

export type CustomerUpdate = Partial<CustomerCreate>;
