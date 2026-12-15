import { TENANT } from "@/lib/api/config";

/**
 * The services the landing page features (service cards) and the ad landing pages preselect —
 * ids from the backend seed of each shop. Barber Rooms is the site; the demo shop
 * (the-barber-news, db/demo) is what CI's E2E tests run against.
 */
const BY_TENANT = {
  "barber-rooms": {
    haircut: "b2c0f7e1-0000-4000-8000-000000000101", // Cut & Finish (db/barber-rooms)
    beard: "b2c0f7e1-0000-4000-8000-000000000102", // Shave & Finish
    package: "b2c0f7e1-0000-4000-8000-000000000106", // Joe Pesci package
  },
  "the-barber-news": {
    haircut: "7b3f1c2e-0000-4000-8000-000000000101", // db/demo
    beard: "7b3f1c2e-0000-4000-8000-000000000102",
    package: "7b3f1c2e-0000-4000-8000-000000000103",
  },
};

export const FEATURED_SERVICES = BY_TENANT[TENANT as keyof typeof BY_TENANT] ?? BY_TENANT["barber-rooms"];
