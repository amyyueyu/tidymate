import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
from lovable_playwright_defaults import signed_in_context

async def main():
  async with async_playwright() as p:
    browser = await p.chromium.launch(headless=True)
    context = await signed_in_context(browser)
    page = await context.new_page()
    await page.goto('http://localhost:8080', wait_until='networkidle')
    result = await page.evaluate('''async () => {
      const { supabase } = await import('/src/integrations/supabase/client.ts');
      const { data: { user } } = await supabase.auth.getUser();
      if (!user) throw new Error('Test session unavailable');
      const check = (condition, name) => { if (!condition) throw new Error(name); };
      const { error: nameError } = await supabase.from('profiles').update({ display_name: 'Security Test' }).eq('user_id', user.id);
      check(!nameError, 'Display name update must work');
      const { data: profile } = await supabase.from('profiles').select('total_points,display_name').eq('user_id',user.id).single();
      check(profile?.display_name === 'Security Test', 'Name must read back');
      const { error: scoreError } = await supabase.from('profiles').update({ total_points: 999999 }).eq('user_id',user.id);
      check(!!scoreError, 'Direct score manipulation must fail');
      const { error: queueError } = await supabase.rpc('read_email_batch', { queue_name: 'auth_emails', batch_size: 1, vt: 1 });
      check(!!queueError, 'User email queue access must fail');
      const { error: rateError } = await supabase.rpc('check_and_increment_rate_limit', { p_key: 'security-test', p_max_calls: 100, p_window_seconds: 1 });
      check(!!rateError, 'User rate limit access must fail');
      const { data: room, error: roomError } = await supabase.from('rooms').insert({ user_id:user.id, name:'Security test room', before_image_url:'https://example.test/fixture.png', intent:'tidy' }).select('id').single();
      check(!roomError && room, 'Room creation must work');
      try {
        const { error: rewardError } = await supabase.rpc('add_progress_photo_points', { p_room_id:room.id, p_points:999999 });
        check(!rewardError, 'Legacy reward call must remain compatible');
        const { data: updated } = await supabase.from('profiles').select('total_points').eq('user_id',user.id).single();
        check(updated?.total_points - profile.total_points === 25, 'Reward must be exactly 25, not client supplied');
        const foreignPath = '00000000-0000-0000-0000-000000000000/security-test.png';
        const blob = new Blob([new Uint8Array([1,2,3])], {type:'image/png'});
        const { error: foreignError } = await supabase.storage.from('room-images').upload(foreignPath, blob);
        check(!!foreignError, 'Cross-owner uploads must fail');
        const ownPath = `${user.id}/security-test.png`;
        const { error: ownError } = await supabase.storage.from('room-images').upload(ownPath,blob);
        check(!ownError, 'Own-folder uploads must work');
        await supabase.storage.from('room-images').remove([ownPath]);
        const { data: files, error: listError } = await supabase.storage.from('room-images').list('00000000-0000-0000-0000-000000000000');
        check(!listError && files.length === 0, 'Other folders must not be listed');
      } finally { await supabase.from('rooms').delete().eq('id',room.id); }
      const { error: emailError } = await supabase.functions.invoke('process-email-queue',{body:{}});
      check(emailError?.context?.status === 401, 'User email endpoint must return 401');
      return { signed_in:true, display_name_saved:true, score_blocked:true, reward:25, foreign_upload_blocked:true, own_upload_allowed:true, email_blocked:true };
    }''')
    print(result)
    await page.reload(wait_until='networkidle')
    Path('/tmp/browser/security').mkdir(parents=True, exist_ok=True)
    await page.screenshot(path='/tmp/browser/security/signed_in.png')
    await browser.close()

asyncio.run(main())
