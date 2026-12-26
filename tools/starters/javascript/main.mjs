// Sort one support message: act when the model is sure, ask a person when it isn't.
import { Budget } from "./budget.mjs";
import { route } from "./route.mjs";

const text = process.argv.slice(2).join(" ") || "Hi, I was charged twice last week. Can I get one of those payments back?";
const { queue, why } = await route(text, new Budget(1.0));
console.log(`${queue}  (${why})`);
