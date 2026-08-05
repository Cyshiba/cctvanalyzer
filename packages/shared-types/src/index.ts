// Shared TypeScript types between web and api-gateway.
// Expanded in Phase 1 build-out to mirror packages/db schema exactly.

export type SubscriptionPlanName = "free" | "basic" | "professional" | "enterprise";

export type CaseStatus = "open" | "in_review" | "closed" | "archived";

export type EvidenceType = "video" | "image";

export type DetectionObjectType =
  | "person" | "face" | "vehicle" | "plate"
  | "helmet" | "bag" | "weapon" | "animal" | "object";

export type EnhancementOperation =
  | "super_resolution" | "deblur" | "sharpen" | "denoise"
  | "brightness" | "contrast" | "color_correction" | "low_light";

export interface AIProviderConfig {
  name: string;
  apiUrl: string;
  defaultModel: string;
  temperature: number;
  maxTokens: number;
  timeoutSeconds: number;
  maxRetries: number;
  enabled: boolean;
}
