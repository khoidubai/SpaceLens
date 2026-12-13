export const MANUAL_STORAGE = 'spacelens.phase1a.room.v1';
export function storageForReview(id) {
  if (id === null) return MANUAL_STORAGE;
  if (!/^[a-f0-9]{32}$/.test(id)) throw new Error('Invalid review ID');
  return 'spacelens.phase1b.editor.' + id;
}
