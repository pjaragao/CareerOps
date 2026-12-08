-- Migration V26 (2026-12-07): Pattern-adaptive LinkedIn comment classification & recommended angle.
ALTER TABLE public.linkedin_engagement
  ADD COLUMN IF NOT EXISTS post_pattern TEXT,
  ADD COLUMN IF NOT EXISTS recommended_angle TEXT,
  ADD COLUMN IF NOT EXISTS pattern_reason TEXT;
