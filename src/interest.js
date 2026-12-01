/* INTEREST (owner 2026-11-23) — programme waitlist: name + email + mobile -> booking API /api/interest. */
(function () {
  'use strict';
  var API = window.AIDE_BOOKING_API || 'https://blugul1.pythonanywhere.com/booking';
  var LANG = (document.documentElement.lang || 'en').slice(0, 2);
  var STR = {
    en: { title: 'I am interested in', name: 'Your name', email: 'Email', mobile: 'Mobile / WhatsApp', namePh: 'Your full name', emailPh: 'you@example.com', mobilePh: '03xx xxxxxxx', submit: 'Tell me when it opens', sending: 'Sending...', note: 'We will email and WhatsApp you as soon as dates are announced. No spam, no sharing.', okTitle: 'You are on the list.', ok: 'We will email and WhatsApp you as soon as dates are announced.', alreadyTitle: 'Already on the list.', already: 'You are already on the list for this programme. We will be in touch when dates are announced.', err: 'Something went wrong. Please try again, or message us on WhatsApp.', close: 'Close', badName: 'Please enter your name.', badEmail: 'Please enter a valid email.', badMobile: 'Please enter a valid mobile number (10 to 15 digits).' },
    ur: { title: 'مجھے دلچسپی ہے', name: 'آپ کا نام', email: 'ای میل', mobile: 'موبائل / واٹس ایپ', namePh: 'آپ کا پورا نام', emailPh: 'you@example.com', mobilePh: '03xx xxxxxxx', submit: 'کھلتے ہی مجھے بتائیں', sending: 'بھیجا جا رہا ہے...', note: 'تاریخیں اعلان ہوتے ہی ہم آپ کو ای میل اور واٹس ایپ پر بتائیں گے۔ کوئی سپیم نہیں، کوئی شیئرنگ نہیں۔', okTitle: 'آپ فہرست میں شامل ہو گئے۔', ok: 'تاریخیں اعلان ہوتے ہی ہم آپ کو ای میل اور واٹس ایپ پر بتائیں گے۔', alreadyTitle: 'آپ پہلے سے فہرست میں ہیں۔', already: 'آپ اس پروگرام کی فہرست میں پہلے سے شامل ہیں۔ تاریخیں اعلان ہوتے ہی ہم رابطہ کریں گے۔', err: 'کچھ غلط ہو گیا۔ دوبارہ کوشش کریں، یا واٹس ایپ پر پیغام بھیجیں۔', close: 'بند کریں', badName: 'براہِ کرم اپنا نام لکھیں۔', badEmail: 'براہِ کرم درست ای میل لکھیں۔', badMobile: 'براہِ کرم درست موبائل نمبر لکھیں (10 تا 15 ہندسے)۔' },
    ar: { title: 'أنا مهتم ببرنامج', name: 'اسمك', email: 'البريد الإلكتروني', mobile: 'الجوال / واتساب', namePh: 'اسمك الكامل', emailPh: 'you@example.com', mobilePh: '03xx xxxxxxx', submit: 'أخبرني عند فتحها', sending: 'جارٍ الإرسال...', note: 'سنرسل لك بريدًا إلكترونيًا ورسالة واتساب فور الإعلان عن المواعيد. لا رسائل مزعجة، ولا مشاركة لبياناتك.', okTitle: 'تمت إضافتك إلى القائمة.', ok: 'سنرسل لك بريدًا إلكترونيًا ورسالة واتساب فور الإعلان عن المواعيد.', alreadyTitle: 'أنت مسجل بالفعل.', already: 'أنت مسجل بالفعل في قائمة هذا البرنامج. سنتواصل معك عند الإعلان عن المواعيد.', err: 'حدث خطأ ما. حاول مرة أخرى، أو راسلنا على واتساب.', close: 'إغلاق', badName: 'يرجى إدخال اسمك.', badEmail: 'يرجى إدخال بريد إلكتروني صحيح.', badMobile: 'يرجى إدخال رقم جوال صحيح (10 إلى 15 رقمًا).' }
  };
  var NAMES = {
    en: { pldp: 'Prophetic Leadership (PLDP)', habits: 'Habit Architecture', sales: 'Behavioural Sales', teach: 'Teach With Heart', homes: 'Strong Homes', rise: 'RISE Youth Life Design', 'faisla-hosh': 'Faisla-e-Hosh', 'dirham-dinar': 'Dirham o Dinar', 'qiyadat-asar': 'Qiyadat-e-Asar', 'jazbat-khel': 'Jazbat ka Khel', meezan: 'Meezan', 'ek-second-waqfa': 'Ek Second ka Waqfa', 'saat-baatein': 'Saat Baatein, Ek Zindagi', 'qiyadat-lab': 'Qiyadat ki Tajurba Gah', 'naseem-akhtar': 'Naseem-e-Akhtar', 'soch-safai': 'Soch ki Safai' },
    ur: { pldp: 'اسوۂ قیادت', habits: 'عادت کا چراغ', sales: 'اعتماد کی تجارت', teach: 'دل کی تدریس', homes: 'گھر کا چراغ', rise: 'اُڑان کا نقشہ', 'faisla-hosh': 'فیصلہِ ہوش', 'dirham-dinar': 'درہم و دینار', 'qiyadat-asar': 'قیادتِ اثر', 'jazbat-khel': 'جذبات کا کھیل', meezan: 'میزان', 'ek-second-waqfa': 'ایک سیکنڈ کا وقفہ', 'saat-baatein': 'سات باتیں، ایک زندگی', 'qiyadat-lab': 'قیادت کی تجربہ گاہ', 'naseem-akhtar': 'نسیمِ اختر', 'soch-safai': 'سوچ کی صفائی' },
    ar: { pldp: 'القيادة (PLDP)', habits: 'بناء العادات', sales: 'المبيعات السلوكية', teach: 'التدريس', homes: 'بيوت قوية', rise: 'RISE للشباب', 'faisla-hosh': 'قرار رشيد', 'dirham-dinar': 'درهم ودينار', 'qiyadat-asar': 'قيادة الأثر', 'jazbat-khel': 'لعبة المشاعر', meezan: 'الميزان', 'ek-second-waqfa': 'وقفة ثانية', 'saat-baatein': 'سبع محادثات', 'qiyadat-lab': 'مختبر القيادة', 'naseem-akhtar': 'نسيم أختر', 'soch-safai': 'صفاء الفكر' }
  };
  var T = STR[LANG] || STR.en;
  var NM = NAMES[LANG] || NAMES.en;
  var overlay = null, formBox = null, okBox = null, okTitle = null, okText = null, errBox = null, submitBtn = null;
  var nameIn = null, emailIn = null, mobileIn = null, titleEl = null, prog = 'pldp';

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function build() {
    overlay = el('div', 'int-overlay');
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-modal', 'true');
    var card = el('div', 'int-card');
    var x = el('button', 'int-x', '×');
    x.setAttribute('type', 'button');
    x.setAttribute('aria-label', T.close);
    x.addEventListener('click', close);
    card.appendChild(x);
    titleEl = el('h3', null, '');
    card.appendChild(titleEl);
    formBox = el('div', null, null);
    var sub = el('p', 'int-sub', T.note);
    formBox.appendChild(sub);
    errBox = el('p', 'int-err', '');
    formBox.appendChild(errBox);
    var f1 = el('div', 'int-field');
    f1.appendChild(el('label', null, T.name));
    nameIn = el('input', null, null);
    nameIn.setAttribute('type', 'text');
    nameIn.setAttribute('name', 'name');
    nameIn.setAttribute('placeholder', T.namePh);
    nameIn.setAttribute('autocomplete', 'name');
    nameIn.setAttribute('maxlength', '80');
    f1.appendChild(nameIn);
    formBox.appendChild(f1);
    var f2 = el('div', 'int-field');
    f2.appendChild(el('label', null, T.email));
    emailIn = el('input', null, null);
    emailIn.setAttribute('type', 'email');
    emailIn.setAttribute('name', 'email');
    emailIn.setAttribute('placeholder', T.emailPh);
    emailIn.setAttribute('autocomplete', 'email');
    emailIn.setAttribute('maxlength', '120');
    f2.appendChild(emailIn);
    formBox.appendChild(f2);
    var f3 = el('div', 'int-field');
    f3.appendChild(el('label', null, T.mobile));
    mobileIn = el('input', null, null);
    mobileIn.setAttribute('type', 'tel');
    mobileIn.setAttribute('name', 'mobile');
    mobileIn.setAttribute('placeholder', T.mobilePh);
    mobileIn.setAttribute('autocomplete', 'tel');
    mobileIn.setAttribute('dir', 'ltr');
    mobileIn.setAttribute('maxlength', '20');
    f3.appendChild(mobileIn);
    formBox.appendChild(f3);
    var actions = el('div', 'int-actions');
    submitBtn = el('button', 'int-submit', T.submit);
    submitBtn.setAttribute('type', 'button');
    submitBtn.addEventListener('click', submit);
    actions.appendChild(submitBtn);
    var cb = el('button', 'int-close-btn', T.close);
    cb.setAttribute('type', 'button');
    cb.addEventListener('click', close);
    actions.appendChild(cb);
    formBox.appendChild(actions);
    card.appendChild(formBox);
    okBox = el('div', 'int-ok');
    okBox.appendChild(el('div', 'int-tick', '✓'));
    okTitle = el('h3', null, '');
    okBox.appendChild(okTitle);
    okText = el('p', null, '');
    okBox.appendChild(okText);
    var okClose = el('button', 'int-close-btn', T.close);
    okClose.setAttribute('type', 'button');
    okClose.style.marginTop = '18px';
    okClose.addEventListener('click', close);
    okBox.appendChild(okClose);
    card.appendChild(okBox);
    overlay.appendChild(card);
    overlay.addEventListener('click', function (e) { if (e.target === overlay) close(); });
    document.body.appendChild(overlay);
  }

  function showErr(msg) {
    errBox.textContent = msg;
    errBox.classList.add('int-show');
  }
  function hideErr() { errBox.classList.remove('int-show'); }

  function open(p) {
    if (!overlay) build();
    prog = (NAMES[LANG] || NAMES.en)[p] ? p : 'pldp';
    titleEl.textContent = T.title + ' — ' + (NM[prog] || prog);
    formBox.style.display = '';
    okBox.classList.remove('int-show');
    hideErr();
    submitBtn.disabled = false;
    submitBtn.textContent = T.submit;
    overlay.classList.add('int-open');
    if (nameIn) nameIn.focus();
  }

  function close() {
    if (overlay) overlay.classList.remove('int-open');
  }

  function submit() {
    hideErr();
    var name = (nameIn.value || '').trim();
    var email = (emailIn.value || '').trim();
    var mobile = (mobileIn.value || '').replace(/[\s\-]/g, '');
    if (!name) { showErr(T.badName); nameIn.focus(); return; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { showErr(T.badEmail); emailIn.focus(); return; }
    if (!/^\+?\d{10,15}$/.test(mobile)) { showErr(T.badMobile); mobileIn.focus(); return; }
    submitBtn.disabled = true;
    submitBtn.textContent = T.sending;
    fetch(API + '/api/interest', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ programme: prog, name: name, email: email, mobile: mobile, lang: LANG })
    }).then(function (r) { return r.json().then(function (j) { return { status: r.status, body: j }; }); }).then(function (res) {
      submitBtn.disabled = false;
      submitBtn.textContent = T.submit;
      if (!res.body || !res.body.ok) {
        showErr((res.body && res.body.message) ? res.body.message : T.err);
        return;
      }
      formBox.style.display = 'none';
      if (res.body.already) {
        okTitle.textContent = T.alreadyTitle;
        okText.textContent = T.already;
      } else {
        okTitle.textContent = T.okTitle;
        okText.textContent = T.ok;
      }
      okBox.classList.add('int-show');
    }).catch(function () {
      submitBtn.disabled = false;
      submitBtn.textContent = T.submit;
      showErr(T.err);
    });
  }

  document.addEventListener('click', function (e) {
    var btn = e.target.closest ? e.target.closest('[data-interest-open]') : null;
    if (!btn) return;
    e.preventDefault();
    open(btn.getAttribute('data-programme') || 'pldp');
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && overlay && overlay.classList.contains('int-open')) close();
  });

  /* Inline lead forms (owner 2026-12-02): email + phone in place of schedule. */
  function bindLeadForms() {
    var forms = document.querySelectorAll('form.lead-form');
    Array.prototype.forEach.call(forms, function (form) {
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        var msg = form.querySelector('.lf-msg');
        var btn = form.querySelector('.lf-submit');
        var nameEl = form.querySelector('[name="name"]');
        var emailEl = form.querySelector('[name="email"]');
        var mobileEl = form.querySelector('[name="mobile"]');
        var name = nameEl ? (nameEl.value || '').trim() : '';
        var email = emailEl ? (emailEl.value || '').trim() : '';
        var mobile = mobileEl ? (mobileEl.value || '').replace(/[\s\-]/g, '') : '';
        function show(text, ok) {
          if (!msg) return;
          msg.textContent = text;
          msg.classList.add('lf-show');
          msg.classList.toggle('lf-ok', !!ok);
        }
        if (!name) { show(T.badName, false); if (nameEl) nameEl.focus(); return; }
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { show(T.badEmail, false); if (emailEl) emailEl.focus(); return; }
        if (!/^\+?\d{10,15}$/.test(mobile)) { show(T.badMobile, false); if (mobileEl) mobileEl.focus(); return; }
        var slug = form.getAttribute('data-programme') || 'pldp';
        if (!(NAMES[LANG] || NAMES.en)[slug]) slug = 'pldp';
        if (btn) { btn.disabled = true; btn.textContent = T.sending; }
        fetch(API + '/api/interest', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ programme: slug, name: name, email: email, mobile: mobile, lang: LANG })
        }).then(function (r) { return r.json().then(function (j) { return { status: r.status, body: j }; }); }).then(function (res) {
          if (btn) { btn.disabled = false; btn.textContent = btn.getAttribute('data-label') || T.submit; }
          if (!res.body || !res.body.ok) {
            show((res.body && res.body.message) ? res.body.message : T.err, false);
            return;
          }
          show(res.body.already ? T.already : T.ok, true);
          form.reset();
        }).catch(function () {
          if (btn) { btn.disabled = false; btn.textContent = btn.getAttribute('data-label') || T.submit; }
          show(T.err, false);
        });
      });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bindLeadForms);
  else bindLeadForms();
})();
