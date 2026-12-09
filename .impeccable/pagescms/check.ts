// Checks .pages.yml against the Pages CMS schema. Run from a scratch folder:
//   npm init -y >/dev/null && npm i -s zod@3 yaml tsx && cp <repo>/.impeccable/pagescms/*.ts . && npx tsx check.ts <repo>/.pages.yml
import YAML from "yaml"; import { readFileSync } from "fs"; import { ConfigSchema } from "./config-schema";
const r = ConfigSchema.safeParse(YAML.parse(readFileSync(process.argv[2], "utf8")));
console.log(r.success ? "VALID" : JSON.stringify(r.error.issues, null, 1));
