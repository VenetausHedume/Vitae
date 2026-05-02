file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Fix the profile save - clean up fields and make non-blocking
old_save = """localStorage.setItem('vitae-profile',JSON.stringify(profile));
  // Save profile to Supabase user_profiles table
  if(window._authUser){
    try{
      const row={...profile,id:window._authUser.id};
      delete row.created;
      await sb.from('user_profiles').upsert(row);
    }catch(e){console.error('Profile save error:',e);}
  }"""

new_save = """localStorage.setItem('vitae-profile',JSON.stringify(profile));
  // Save profile to Supabase user_profiles table (non-blocking)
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
        continent:profile.continent,
        ethnicity:profile.ethnicity,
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

content = content.replace(old_save, new_save)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Fixed! Profile save is now non-blocking and uses exact column names.")
