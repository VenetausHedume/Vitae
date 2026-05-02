import re

file_path = r"C:\Users\chigu\vitae\frontend\dashboard.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add Supabase JS CDN before </head>
if 'supabase-js@2' not in content:
    content = content.replace(
        '</head>',
        '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>\n</head>'
    )

# 2. Add Supabase init + auth check at the start of the main script
old_cursor = "// \u2500\u2500 Cursor \u2500\u2500"
new_cursor = """// ── Supabase Init ──
const SUPABASE_URL="https://igmcjyutddhvnwjtbcwn.supabase.co";
const SUPABASE_ANON="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlnbWNqeXV0ZGRodm53anRiY3duIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQ2NTgwOTcsImV4cCI6MjA5MDIzNDA5N30.S-j-QU6qLtAMGm0OmH98YskCbSL8wTMhx8EM1L-V0_c";
const sb=supabase.createClient(SUPABASE_URL,SUPABASE_ANON);

// ── Auth Check ──
(async function checkAuth(){
  const{data:{session}}=await sb.auth.getSession();
  if(!session){window.location.href='login.html';return;}
  // Load profile from Supabase if not in localStorage
  if(!localStorage.getItem('vitae-profile')){
    const{data:prof}=await sb.from('user_profiles').select('*').eq('id',session.user.id).single();
    if(prof) localStorage.setItem('vitae-profile',JSON.stringify(prof));
    else{window.location.href='login.html';return;}
  }
})();

// ── Cursor ──"""
content = content.replace(old_cursor, new_cursor, 1)

# 3. Update Sign Out link to actually sign out
content = content.replace(
    '''<a href="index.html" class="tn-tab"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg><span>Sign Out</span></a>''',
    '''<a href="#" onclick="doSignOut()" class="tn-tab"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg><span>Sign Out</span></a>'''
)

# 4. Add signout function before theme toggle
signout_script = '''<script>
async function doSignOut(){
  await sb.auth.signOut();
  localStorage.removeItem('vitae-profile');
  localStorage.removeItem('vitae-program');
  localStorage.removeItem('vitae-auth');
  window.location.href='index.html';
}
</script>
'''
content = content.replace('<button class="theme-toggle"', signout_script + '<button class="theme-toggle"', 1)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("dashboard.html updated!")
print("  1. Added Supabase JS CDN")
print("  2. Auth check on load - redirects to login if not authenticated")
print("  3. Loads profile from Supabase if not cached")
print("  4. Sign Out button actually signs out and clears data")
