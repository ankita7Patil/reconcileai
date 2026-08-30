export type Dashboard = {
  summary: Record<string, number>;
  status_distribution: { name: string; value: number }[];
  exception_categories: { name: string; value: number }[];
  confidence_distribution: { name: string; value: number }[];
  daily_trend: { date: string; transactions: number; matched: number; amount: number; match_rate: number }[];
};

export type Transaction = {
  id: number;
  transaction_id: string;
  invoice_id?: string;
  customer_name?: string;
  payment_method?: string;
  status: string;
  status_label: string;
  match_type: string;
  confidence: number;
  expected_amount: number;
  actual_amount: number;
  difference: number;
  evidence: string;
  explanation: string;
  auto_reconciled: boolean;
};

export type ExceptionRow = {
  id: number;
  transaction_id: string;
  exception_type: string;
  severity: string;
  confidence: number;
  expected_amount: number;
  actual_amount: number;
  difference: number;
  evidence: string;
  recommended_action: string;
  human_review_required: boolean;
  review_status: string;
};

export type Audit = {
  id: number;
  timestamp: string;
  actor: string;
  action: string;
  entity_type: string;
  entity_id: string;
  details: string;
};
