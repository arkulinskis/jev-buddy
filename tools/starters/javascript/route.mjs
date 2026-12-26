// Your questions and your routing. Change this file.
import { BudgetReached } from "./budget.mjs";
import { ask, JevError } from "./jev.mjs";

export const QUESTIONS = {
  team: {
    type: "choice",
    instructions: "Which team should handle this customer message?",
    criteria: {
      billing: "Charges, invoices, refunds, plan prices",
      tech: "Bugs, crashes, login and password problems",
      other: "None of the above, or not enough information",
    },
  },
  wants_refund: { type: "noul", instructions: "Is the customer asking for money back?" },
};

/** Returns { queue, why }. Every problem ends at a person, never at a guess. */
export async function route(message, budget) {
  let answers;
  try {
    ({ answers } = await ask(message, QUESTIONS, { budget }));
  } catch (e) {
    if (e instanceof BudgetReached) return { queue: "human", why: `budget: ${e.message}` };
    if (e instanceof JevError) return { queue: "human", why: `error ${e.message}` };
    throw e;
  }
  const team = answers.team;
  if (!team || team.choice === "other" || (team.confidence ?? 0) < 0.7) return { queue: "human", why: "not sure enough" };
  return { queue: team.choice, why: `confidence ${team.confidence.toFixed(2)}` };
}
