declare module "*/analyzer.mjs" {
  type Result = {
    valid: boolean;
    summary: string;
    warning: boolean;
    findings: {label: string; detail: string}[];
    safetyAdvice: string[];
  };
  export function analyseText(text: string): Result;
  export function analyseUrl(url: string): Result;
}
declare module "*/assistant-kb.mjs" {
  export function findLocalAnswer(question: string): {answer:string; steps:string[]};
}
