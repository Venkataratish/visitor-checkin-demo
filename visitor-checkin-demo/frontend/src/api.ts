// All frontend-to-backend communication is kept here so it is easy to follow.
export const API = import.meta.env.VITE_API_URL ?? 'http://localhost:8000';

export type Visitor = { id:number; full_name:string; email:string; phone:string; company:string; created_at:string; updated_at:string };
export type Host = { id:number; name:string; email:string; department:string; active:boolean };
export type Business = { id:number; name:string; active:boolean };
export type Visit = { id:string; purpose:string; visit_date:string; check_in_time:string; visit_status:string; visitor:Visitor; host:Host; business:Business };

async function request<T>(path:string, options?:RequestInit):Promise<T> {
  const response = await fetch(`${API}${path}`, { headers:{'Content-Type':'application/json'}, ...options });
  if (!response.ok) {
    const body = await response.json().catch(()=>({detail:'Something went wrong'}));
    throw new Error(body.detail ?? 'Something went wrong');
  }
  return response.json();
}
export const api = {
  hosts:()=>request<Host[]>('/api/hosts'), businesses:()=>request<Business[]>('/api/businesses'),
  search:(email:string)=>request<Visitor>(`/api/visitors/search?email=${encodeURIComponent(email)}`),
  createVisitor:(data:Omit<Visitor,'id'|'created_at'|'updated_at'>)=>request<Visitor>('/api/visitors',{method:'POST',body:JSON.stringify(data)}),
  createVisit:(data:{visitor_id:number;host_id:number;business_id:number;purpose:string})=>request<Visit>('/api/visits',{method:'POST',body:JSON.stringify(data)}),
  recent:()=>request<Visit[]>('/api/visits/recent'), stats:()=>request<{total_visitors:number;todays_visits:number}>('/api/dashboard/stats'),
};

