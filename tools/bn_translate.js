#!/usr/bin/env node
/**
 * Build-time Bangla static HTML translator for udcemon.me /bn/ pages.
 * Uses the repository's own lang_js dictionary (BN + trBn) and data-bn attributes
 * so Googlebot, Bingbot, and AI crawlers receive real Bangla HTML without JS.
 *
 * Usage: node tools/bn_translate.js <lang_js_path> <input_json> <output_json>
 */
const fs = require('fs');
const vm = require('vm');

const [, , langJsPath, inJsonPath, outJsonPath] = process.argv;
const langCode = fs.readFileSync(langJsPath, 'utf8');

// Run lang_js in a lightweight sandbox to expose window.__I18N.trBn
const sandbox = {
  window: {},
  document: {
    documentElement: { lang: 'bn' },
    title: '',
    body: null,
    querySelector: () => null,
    createTreeWalker: () => ({ nextNode: () => false })
  },
  NodeFilter: { SHOW_TEXT: 4 },
  WeakMap
};
vm.createContext(sandbox);
vm.runInContext(langCode, sandbox);

const trBn = sandbox.window.__I18N.trBn;

// Extra high-value Bangladesh UI & section translations not in base BN dict
const EXTRA_BN = {
  "Flagship Products": "মূল প্রোডাক্টসমূহ",
  "BDRIS & Union Parishad Desk Tools": "BDRIS ও ইউনিয়ন পরিষদ ডেস্ক টুলস",
  "Platform Systems & Engineering Utilities": "প্ল্যাটফর্ম সিস্টেম ও ইঞ্জিনিয়ারিং টুলস",
  "Message on WhatsApp": "হোয়াটসঅ্যাপে মেসেজ দিন",
  "WhatsApp": "হোয়াটসঅ্যাপ",
  "WhatsApp: 01336710020 (Repdoc Support)": "হোয়াটসঅ্যাপ: 01336710020 (Repdoc সাপোর্ট)",
  "Tell me the desk problem that keeps repeating. Message me on WhatsApp.": "ডেস্কে যে কাজটা বারবার আটকে যায় সেটা বলুন। হোয়াটসঅ্যাপে মেসেজ দিন।",
  "Product updates, operator tips, and new tool releases — shared regularly in Bangla.": "প্রোডাক্ট আপডেট, অপারেটর টিপস এবং নতুন টুল রিলিজ — নিয়মিত বাংলায় শেয়ার করা হয়।",
  "Audience": "ব্যবহারকারী",
  "Platform": "প্ল্যাটফর্ম",
  "Union Parishad & UDC Operators": "ইউনিয়ন পরিষদ ও UDC অপারেটর",
  "Problem Solved": "যে সমস্যার সমাধান করে",
  "How Operators Use It": "অপারেটররা যেভাবে ব্যবহার করেন",
  "Verified Scope": "যাচাইকৃত তথ্য",
  "Ask on WhatsApp": "হোয়াটসঅ্যাপে জিজ্ঞেস করুন",
  "View Details >>": "বিস্তারিত দেখুন >>",
  "All Projects": "সব প্রজেক্ট",
  "Back": "পিছনে",
  "Visit Live": "লাইভ দেখুন",
  "Related Projects": "সম্পর্কিত প্রজেক্ট",
  "Email Me": "ইমেইল করুন",
  "Facebook": "ফেসবুক",
  "EXPLORE": "এক্সপ্লোর",
  "DISCOVER": "আবিষ্কার",
  "TOOLS": "টুলস",
  "GET IN TOUCH": "যোগাযোগ",
  "MY APPS & TOOLS": "আমার অ্যাপ ও টুলস",
  "MORE": "আরও"
};

function translateText(str) {
  const core = str.replace(/\s+/g, ' ').trim();
  if (!core) return str;
  if (EXTRA_BN[core]) {
    const lead = str.match(/^\s*/)[0];
    const tail = str.match(/\s*$/)[0];
    return lead + EXTRA_BN[core] + tail;
  }
  const out = trBn(core);
  if (out && out !== core) {
    const lead = str.match(/^\s*/)[0];
    const tail = str.match(/\s*$/)[0];
    return lead + out + tail;
  }
  return str;
}

function translateHtml(html) {
  // 1. Replace inner text of elements carrying data-bn="..."
  html = html.replace(
    /(<([a-z0-9]+)\b[^>]*\bdata-bn="([^"]+)"[^>]*>)([^<]*)(<\/\2>)/gi,
    (m, open, tag, bnVal, inner, close) => open + bnVal + close
  );

  // 2. Translate plain text nodes outside <script>, <style>, <svg>, .lang buttons
  const tokens = html.split(/(<[^>]+>)/g);
  let skipDepth = 0;
  let inLang = 0;
  for (let i = 0; i < tokens.length; i++) {
    const tok = tokens[i];
    if (!tok) continue;
    if (tok.startsWith('<')) {
      const lower = tok.toLowerCase();
      if (/^<(script|style|svg)\b/.test(lower) && !/\/>$/.test(lower)) skipDepth++;
      else if (/^<\/(script|style|svg)>/.test(lower)) skipDepth = Math.max(0, skipDepth - 1);
      if (/^<div\b[^>]*class="[^"]*\blang\b/.test(lower)) inLang++;
      else if (inLang > 0 && /^<\/div>/.test(lower)) inLang--;
      continue;
    }
    if (skipDepth > 0 || inLang > 0) continue;
    // Skip if already predominantly Bengali
    if (/[\u0980-\u09FF]{3,}/.test(tok)) continue;
    tokens[i] = translateText(tok);
  }
  return tokens.join('');
}

const input = JSON.parse(fs.readFileSync(inJsonPath, 'utf8'));
const output = {};
for (const [key, html] of Object.entries(input)) {
  output[key] = translateHtml(html);
}
fs.writeFileSync(outJsonPath, JSON.stringify(output), 'utf8');
