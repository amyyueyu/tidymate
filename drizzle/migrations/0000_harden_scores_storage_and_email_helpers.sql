REVOKE UPDATE, INSERT ON public.profiles FROM PUBLIC, anon, authenticated;
GRANT UPDATE (display_name) ON public.profiles TO authenticated;
GRANT INSERT (user_id, display_name) ON public.profiles TO authenticated;
GRANT ALL ON public.profiles TO service_role;

CREATE OR REPLACE FUNCTION public.add_progress_photo_points(p_room_id uuid, p_points integer)
RETURNS void LANGUAGE sql SECURITY DEFINER SET search_path = public
AS $$ SELECT public.add_progress_photo_points(p_room_id); $$;
COMMENT ON FUNCTION public.add_progress_photo_points(uuid, integer) IS 'Compatibility wrapper: client points are ignored; the server awards 25.';

DROP POLICY IF EXISTS "Authenticated users can upload room images" ON storage.objects;
CREATE POLICY "Authenticated users can upload room images" ON storage.objects FOR INSERT TO authenticated
WITH CHECK (bucket_id = 'room-images' AND (storage.foldername(name))[1] = (select auth.uid())::text);
DROP POLICY IF EXISTS "Room images are publicly accessible" ON storage.objects;
CREATE POLICY "Users can list own room images" ON storage.objects FOR SELECT TO authenticated
USING (bucket_id = 'room-images' AND (storage.foldername(name))[1] = (select auth.uid())::text);
ALTER POLICY "Users can update own room images" ON storage.objects TO authenticated
USING (bucket_id = 'room-images' AND (storage.foldername(name))[1] = (select auth.uid())::text)
WITH CHECK (bucket_id = 'room-images' AND (storage.foldername(name))[1] = (select auth.uid())::text);

ALTER FUNCTION public.enqueue_email(text,jsonb) SET search_path = public;
ALTER FUNCTION public.delete_email(text,bigint) SET search_path = public;
ALTER FUNCTION public.read_email_batch(text,integer,integer) SET search_path = public;
ALTER FUNCTION public.move_to_dlq(text,text,bigint,jsonb) SET search_path = public;

DO $$ DECLARE f record; BEGIN
FOR f IN SELECT p.oid::regprocedure AS signature, p.proname FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='public' AND p.prosecdef LOOP
EXECUTE format('REVOKE EXECUTE ON FUNCTION %s FROM PUBLIC, anon, authenticated', f.signature);
EXECUTE format('GRANT EXECUTE ON FUNCTION %s TO service_role', f.signature);
IF f.proname IN ('add_progress_photo_points','check_and_award_badges','complete_challenge_add_points','complete_decision_add_points','is_admin','get_active_users_stats','get_daily_activity','get_daily_activity_v2','get_full_platform_stats','get_platform_stats','get_premium_stats','get_retention_stats') THEN
EXECUTE format('GRANT EXECUTE ON FUNCTION %s TO authenticated', f.signature);
END IF;
END LOOP;
END $$;