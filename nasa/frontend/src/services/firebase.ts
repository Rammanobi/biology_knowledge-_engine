import { initializeApp } from 'firebase/app';
import { getAuth, GoogleAuthProvider, signInWithPopup, signOut } from 'firebase/auth';
import type { User } from 'firebase/auth';
import { getFirestore, collection, addDoc, serverTimestamp, onSnapshot, query, orderBy } from 'firebase/firestore';

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY,
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN,
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID,
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const googleProvider = new GoogleAuthProvider();
export const db = getFirestore(app);

export const signInWithGoogle = async (): Promise<User> => {
  try {
    const result = await signInWithPopup(auth, googleProvider);
    return result.user;
  } catch (error) {
    console.error('Error signing in with Google:', error);
    throw error;
  }
};

export const logout = async (): Promise<void> => {
  try {
    await signOut(auth);
  } catch (error) {
    console.error('Error signing out:', error);
    throw error;
  }
};

// Chat persistence helpers
export type ChatMessage = {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
};

export const saveMessage = async (sessionId: string, message: ChatMessage) => {
  try {
    const ref = collection(db, 'conversations', sessionId, 'messages');
    await addDoc(ref, {
      role: message.role,
      content: message.content,
      timestamp: serverTimestamp(),
    });
  } catch (e) {
    console.error('Failed to save message:', e);
  }
};

export const subscribeToMessages = (
  sessionId: string,
  cb: (messages: ChatMessage[]) => void
) => {
  const ref = collection(db, 'conversations', sessionId, 'messages');
  const q = query(ref, orderBy('timestamp', 'asc'));
  return onSnapshot(q, (snap) => {
    const msgs: ChatMessage[] = snap.docs.map((d) => {
      const data = d.data() as any;
      return {
        role: data.role,
        content: data.content,
        timestamp: data.timestamp?.toDate?.() ?? new Date(),
      } as ChatMessage;
    });
    cb(msgs);
  });
};
