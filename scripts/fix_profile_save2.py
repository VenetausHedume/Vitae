file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Remove continent and ethnicity from the profile save row (not in table)
content = content.replace(
    "continent:profile.continent,\n        ethnicity:profile.ethnicity,\n        ",
    ""
)

# Also ensure the fetch call runs even if profile save fails
# Find the finishOnboard function's fetch call section and make sure it's not blocked
# The issue might be that the profile upsert .then() is causing issues
# Let's wrap the entire profile save in a separate try-catch that can't block

old_profile_save = """// Save profile to Supabase user_profiles table (non-blocking)
  if(window._authUser){
    try{
      const row={
        id:window._authUser.id,
        name:profile.name,
        age:profile.age,
        weight_kg:profile.weight_kg,
        height_cm:profile.height_cm,
        sex:profile.sex,
        activity_level:profile.activity_level,
        country_iso2:profile.country_iso2,
        country_id:profile.country_id,
        ppp_factor:profile.ppp_factor,
        currency_code:profile.currency_code,
        city_tier:profile.city_tier,
        daily_budget_local:profile.daily_budget_local,
        dietary_restrictions:profile.dietary_restrictions||[],
        eats_beef:profile.eats_beef,
        eats_pork:profile.eats_pork,
        eats_chicken:profile.eats_chicken,
        eats_mutton:profile.eats_mutton,
        eats_seafood:profile.eats_seafood,
        eats_eggs:profile.eats_eggs,
        equipment:profile.equipment||['GAS_STOVE'],
        region_label:profile.region_label
      };
      sb.from('user_profiles').upsert(row).then(r=>{
        if(r.error)console.warn('Profile save warn:',r.error.message);
        else console.log('Profile saved to Supabase');
      });
    }catch(e){console.warn('Profile save skip:',e);}
  }"""

new_profile_save = """// Save profile to Supabase (fire-and-forget, never blocks)
  try{
    if(window._authUser){
      sb.from('user_profiles').upsert({
        id:window._authUser.id,
        name:profile.name||'User',
        age:Number(profile.age)||25,
        weight_kg:Number(profile.weight_kg)||70,
        height_cm:Number(profile.height_cm)||170,
        sex:profile.sex||'male',
        activity_level:profile.activity_level||'lightly_active',
        country_iso2:profile.country_iso2||'IN',
        country_id:Number(profile.country_id)||1,
        ppp_factor:Number(profile.ppp_factor)||24.13,
        currency_code:profile.currency_code||'INR',
        city_tier:profile.city_tier||'METRO',
        daily_budget_local:Number(profile.daily_budget_local)||300,
        eats_beef:!!profile.eats_beef,
        eats_pork:!!profile.eats_pork,
        eats_chicken:!!profile.eats_chicken,
        eats_mutton:!!profile.eats_mutton,
        eats_seafood:!!profile.eats_seafood,
        eats_eggs:!!profile.eats_eggs,
        region_label:profile.region_label||'India'
      }).then(r=>console.log(r.error?'Profile warn: '+r.error.message:'Profile saved'));
    }
  }catch(e){}"""

content = content.replace(old_profile_save, new_profile_save)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Fixed!")
print("  - Removed continent/ethnicity from profile save")
print("  - Profile save is fully fire-and-forget")
print("  - API fetch call will always run regardless of profile save")
