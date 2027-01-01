export interface Photo {
  name: string
  bytes: Uint8Array
}

/** Sends bytes to an address, and rejects when they don't arrive. */
export type Send = (path: string, bytes: Uint8Array) => Promise<void>

/** Uploads a photo and gives the path it is kept at. */
export async function upload(send: Send, photo: Photo): Promise<string> {
  const path = `/photos/${encodeURIComponent(photo.name)}`
  await send(path, photo.bytes)
  return path
}
