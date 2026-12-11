// Usage: HUB_PASS=... node encrypt.mjs <plain.json> <out.enc>
// AES-256-GCM, key = PBKDF2-SHA256(pass, salt, 310000). Output JSON {v,salt,iv,ct} (base64; ct ends with the GCM tag).
import { readFileSync, writeFileSync } from "node:fs";
import { pbkdf2Sync, randomBytes, createCipheriv } from "node:crypto";
const [, , src, out] = process.argv;
const pass = process.env.HUB_PASS;
if (!pass || !src || !out) { console.error("need HUB_PASS, src, out"); process.exit(1); }
const salt = randomBytes(16), iv = randomBytes(12);
const key = pbkdf2Sync(pass, salt, 310000, 32, "sha256");
const c = createCipheriv("aes-256-gcm", key, iv);
const ct = Buffer.concat([c.update(readFileSync(src)), c.final(), c.getAuthTag()]);
writeFileSync(out, JSON.stringify({ v: 1, salt: salt.toString("base64"), iv: iv.toString("base64"), ct: ct.toString("base64") }));
console.log(out, ct.length, "bytes");
