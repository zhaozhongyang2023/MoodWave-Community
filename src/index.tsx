import { callable, definePlugin } from '@decky/api';
import { DialogButton, PanelSectionRow, staticClasses } from '@decky/ui';
import { useEffect, useRef, useState } from 'react';

type Action = 'now' | 'toggle' | 'next' | 'prev' | 'stop';
type Status = { title?: string; playing?: boolean; paused?: boolean; error?: string };
const control = callable<[Action], Status>('control');

function Content() {
  const [state, setState] = useState<Status>({});
  const revision = useRef(0);
  async function update(action: Action) {
    const id = ++revision.current;
    try {
      const next = await control(action);
      if (id === revision.current) setState(next);
    } catch {
      if (id === revision.current) setState({error: '无法连接播放器'});
    }
  }
  useEffect(() => {
    const refresh = () => { void update('now'); };
    refresh();
    const timer = setInterval(refresh, 5000);
    document.addEventListener('visibilitychange', refresh);
    return () => {
      revision.current++;
      clearInterval(timer);
      document.removeEventListener('visibilitychange', refresh);
    };
  }, []);
  return <>
    <PanelSectionRow><div style={{overflowWrap: 'anywhere', padding: '12px 0'}}>
      {state.error || state.title || '~/Music/MoodWave'}
    </div></PanelSectionRow>
    <PanelSectionRow><DialogButton onClick={() => update('toggle')}>
      {state.playing ? '暂停' : state.paused ? '继续播放' : '播放'}
    </DialogButton></PanelSectionRow>
    <PanelSectionRow><DialogButton onClick={() => update('prev')}>上一首</DialogButton></PanelSectionRow>
    <PanelSectionRow><DialogButton onClick={() => update('next')}>下一首</DialogButton></PanelSectionRow>
    <PanelSectionRow><DialogButton onClick={() => update('stop')}>停止</DialogButton></PanelSectionRow>
  </>;
}

export default definePlugin(() => ({
  name: 'MoodWave Community',
  titleView: <div className={staticClasses.Title}>MoodWave Community</div>,
  content: <Content />,
  icon: <span>♫</span>
}));
