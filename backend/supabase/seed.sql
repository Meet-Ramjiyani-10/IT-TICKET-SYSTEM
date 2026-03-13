-- Seed baseline agents.

insert into public.agents (
  agent_code, name, department, specialization, experience,
  availability_status, total_assigned, total_resolved, open_tickets,
  avg_resolution_time, sla_success_rate, csat_avg, escalation_rate, workload_percentage
)
values
  ('AGT-001', 'Sarah Mitchell', 'Infrastructure', 'Server & Network', '6 years', 'Available', 186, 172, 14, '2.1h', 96.2, 4.8, 3.1, 62),
  ('AGT-002', 'David Kim', 'Networking', 'VPN & Firewall', '4 years', 'Busy', 158, 140, 18, '2.4h', 91.5, 4.6, 5.2, 78),
  ('AGT-003', 'Priya Sharma', 'Software', 'Application Support', '5 years', 'Available', 145, 138, 7, '1.9h', 98.1, 4.9, 1.8, 45),
  ('AGT-004', 'James Lee', 'Security', 'Access & Auth', '7 years', 'Overloaded', 132, 110, 22, '3.1h', 78.4, 4.3, 8.7, 95),
  ('AGT-005', 'Maria Garcia', 'Hardware', 'Endpoint & Peripherals', '3 years', 'Available', 120, 108, 12, '2.7h', 88.3, 4.5, 4.6, 58),
  ('AGT-006', 'Alex Turner', 'Database', 'SQL & Backup', '8 years', 'Busy', 98, 84, 14, '3.5h', 82.1, 4.1, 6.9, 82)
on conflict (agent_code) do update
set
  name = excluded.name,
  department = excluded.department,
  specialization = excluded.specialization,
  experience = excluded.experience,
  availability_status = excluded.availability_status,
  total_assigned = excluded.total_assigned,
  total_resolved = excluded.total_resolved,
  open_tickets = excluded.open_tickets,
  avg_resolution_time = excluded.avg_resolution_time,
  sla_success_rate = excluded.sla_success_rate,
  csat_avg = excluded.csat_avg,
  escalation_rate = excluded.escalation_rate,
  workload_percentage = excluded.workload_percentage;
