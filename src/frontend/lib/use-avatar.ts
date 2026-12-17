import { useEffect, useRef, useState } from "react";
import {
  type Avatar,
  type Control,
  type Shape,
  defaults,
  loadAvatar,
  loadControls,
} from "./avatar";

export function useAvatar() {
  const [controls, setControls] = useState<Control[]>([]);
  const [draft, setDraft] = useState<Shape>({});
  const [avatar, setAvatar] = useState<Avatar>();
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const revision = useRef(0);
  const active = useRef<AbortController | null>(null);
  const key = JSON.stringify(draft);

  function change(next: Shape) {
    if (JSON.stringify(next) === key) return;
    // Invalidate synchronously, even before React commits the new effect.
    revision.current++;
    active.current?.abort();
    setFailed(false);
    setDraft(next);
  }

  useEffect(() => {
    if (controls.length) return;
    const abort = new AbortController();
    const timer = setTimeout(() => {
      loadControls(abort.signal)
        .then((list) => {
          if (!abort.signal.aborted) {
            setControls(list);
            setDraft(defaults(list));
          }
        })
        .catch(() => {
          if (!abort.signal.aborted) setFailed(true);
        });
    }, 0);
    return () => {
      clearTimeout(timer);
      abort.abort();
    };
  }, [controls.length, attempt]);

  useEffect(() => {
    if (!controls.length || avatar?.key === key) return;
    const id = revision.current;
    const abort = new AbortController();
    active.current = abort;
    const timer = setTimeout(
      async () => {
        try {
          const next = await loadAvatar(key, abort.signal);
          if (abort.signal.aborted || revision.current !== id)
            next.geometry.dispose();
          else setAvatar(next);
        } catch {
          if (!abort.signal.aborted && revision.current === id) setFailed(true);
        }
      },
      avatar ? 190 : 0,
    );
    return () => {
      clearTimeout(timer);
      abort.abort();
    };
  }, [key, controls.length, avatar, attempt]);

  useEffect(() => () => avatar?.geometry.dispose(), [avatar]);

  return {
    controls,
    draft,
    avatar,
    change,
    failed,
    busy: !failed && avatar?.key !== key,
    reset: () => change(defaults(controls)),
    retry: () => {
      setFailed(false);
      setAttempt((n) => n + 1);
    },
  };
}
