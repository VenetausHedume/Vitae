file_path = r"C:\Users\chigu\vitae\frontend\login.html"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Replace the budget step HTML
old_budget = """tag:'Step 2 of 5 &middot; Budget',
    title:'Your daily food<br><em>budget.</em>',
    sub:'How much can you spend on food per day? We\\'ll build meals within this limit.',
    html:`<div class="form-group"><label class="form-label">Daily Food Budget (in your local currency)</label><div class="input-wrap"><span class="input-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg></span><input class="form-input" id="obBudget" type="number" placeholder="e.g. 300 (INR) or 15 (USD)"/></div></div>
    <p style="font-size:.65rem;color:var(--muted);margin-top:.5rem">Enter the amount in your local currency. Examples: 300 INR, 15 USD, 500 NGN</p>`"""

new_budget = """tag:'Step 2 of 5 &middot; Budget',
    title:'Your daily food<br><em>budget.</em>',
    sub:'How much can you spend on food per day? We\\'ll build meals within this limit.',
    html:`<div class="ob-grid">
      <div class="form-group"><label class="form-label">Currency</label>
        <div class="input-wrap"><span class="input-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg></span>
        <select class="form-input" id="obCurrency" style="padding-left:2.6rem;cursor:pointer;-webkit-appearance:none">
          <option value="INR">\\u20B9 INR (Indian Rupee)</option>
          <option value="USD">$ USD (US Dollar)</option>
          <option value="EUR">\\u20AC EUR (Euro)</option>
          <option value="GBP">\\u00A3 GBP (British Pound)</option>
          <option value="JPY">\\u00A5 JPY (Japanese Yen)</option>
          <option value="CNY">\\u00A5 CNY (Chinese Yuan)</option>
          <option value="BDT">\\u09F3 BDT (Bangladeshi Taka)</option>
          <option value="PKR">\\u20A8 PKR (Pakistani Rupee)</option>
          <option value="LKR">\\u20A8 LKR (Sri Lankan Rupee)</option>
          <option value="NGN">\\u20A6 NGN (Nigerian Naira)</option>
          <option value="KES">KES (Kenyan Shilling)</option>
          <option value="EGP">EGP (Egyptian Pound)</option>
          <option value="ZAR">R ZAR (South African Rand)</option>
          <option value="BRL">R$ BRL (Brazilian Real)</option>
          <option value="MXN">$ MXN (Mexican Peso)</option>
          <option value="ARS">$ ARS (Argentine Peso)</option>
          <option value="THB">\\u0E3F THB (Thai Baht)</option>
          <option value="VND">\\u20AB VND (Vietnamese Dong)</option>
          <option value="IDR">Rp IDR (Indonesian Rupiah)</option>
          <option value="PHP">\\u20B1 PHP (Philippine Peso)</option>
          <option value="MYR">RM MYR (Malaysian Ringgit)</option>
          <option value="KRW">\\u20A9 KRW (Korean Won)</option>
          <option value="SAR">SAR (Saudi Riyal)</option>
          <option value="AED">AED (UAE Dirham)</option>
          <option value="TRY">\\u20BA TRY (Turkish Lira)</option>
          <option value="AUD">A$ AUD (Australian Dollar)</option>
          <option value="CAD">C$ CAD (Canadian Dollar)</option>
          <option value="CLP">$ CLP (Chilean Peso)</option>
          <option value="COP">$ COP (Colombian Peso)</option>
          <option value="PEN">S/ PEN (Peruvian Sol)</option>
        </select></div>
      </div>
      <div class="form-group"><label class="form-label">Daily Food Budget</label>
        <div class="input-wrap"><span class="input-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg></span>
        <input class="form-input" id="obBudget" type="number" placeholder="e.g. 300"/></div>
      </div>
    </div>
    <p style="font-size:.65rem;color:var(--muted);margin-top:.5rem">How much you spend on food daily. We\\'ll plan meals within this.</p>`"""

content = content.replace(old_budget, new_budget)

# Update collectStepData for budget step to also save currency
old_collect_budget = """} else if(curStep===1){
    obData.dailyBudget=parseFloat(document.getElementById('obBudget')?.value)||0;"""
new_collect_budget = """} else if(curStep===1){
    obData.dailyBudget=parseFloat(document.getElementById('obBudget')?.value)||0;
    obData.selectedCurrency=document.getElementById('obCurrency')?.value||'INR';"""
content = content.replace(old_collect_budget, new_collect_budget)

# Update profile creation to use selected currency
content = content.replace(
    "currency_code:r.curr||'INR',",
    "currency_code:obData.selectedCurrency||r.curr||'INR',"
)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Budget step updated with currency selector!")
print("  - 30 currencies available")
print("  - User picks currency first, then enters daily amount")
