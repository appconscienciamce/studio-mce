// Public surface of the Studio module: types, schemas and pure helpers only (R10).
// The Postgres adapter lives in ./server and is never re-exported from here.
export { studioCapabilities } from './domain/capabilities';
export type { StudioCapabilities } from './domain/capabilities';
