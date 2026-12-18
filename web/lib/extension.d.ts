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
  type LocalAssistantReply = {
    answer: string;
    steps: string[];
    sources?: {name: string; url: string; note?: string}[];
    actions?: {label: string; href: string; kind: string}[];
    quickReplies?: string[];
    matchedTopic?: string;
    matchQuality?: string;
    note?: string;
    language?: string;
  };
  type AssistantContext = {
    last_topic: string;
    last_intent: string;
    pending_topic: string;
    channel: string;
    introduced: boolean;
    language: string;
    turns: number;
  };
  export function findLocalAnswer(question: string): LocalAssistantReply;
  export function createConversation(): {
    ask(question: string): LocalAssistantReply & {context: AssistantContext};
    reset(): AssistantContext;
    context(): AssistantContext;
  };
}
