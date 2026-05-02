file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Comment out the entire profile save block - just skip it
old_save = """// Save profile to Supabase (fire-and-forget, never blocks)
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

new_save = """// Profile save to Supabase - skipped for now (localStorage is primary)
  console.log('Profile saved to localStorage. Generating plan...');"""

content = content.replace(old_save, new_save)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Profile save disabled. API call should now fire without any blocking.")
