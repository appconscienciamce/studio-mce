'use server';

import { cookies } from 'next/headers';
import { revalidatePath } from 'next/cache';
import { PERSONA_COOKIE, WORKSPACE_COOKIE, personaKeyOrDefault, workspaceOrDefault } from '@harness/harness/personas';

const COOKIE = { httpOnly: true, sameSite: 'lax' as const, path: '/', secure: process.env.NODE_ENV === 'production' };

export async function setHarnessPersona(key: string) {
  (await cookies()).set(PERSONA_COOKIE, personaKeyOrDefault(key), COOKIE);
  revalidatePath('/', 'layout');
}

export async function setHarnessWorkspace(id: string) {
  (await cookies()).set(WORKSPACE_COOKIE, workspaceOrDefault(id), COOKIE);
  revalidatePath('/', 'layout');
}
