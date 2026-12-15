import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { Shell } from './components/Shell'
import { Splash } from './components/Splash'
import { AppProvider, useApp } from './lib/app'
import { ContentProvider, useContent } from './lib/content'
import Browse from './pages/Browse'
import Home from './pages/Home'
import Library from './pages/Library'
import Me from './pages/Me'
import Quiz, { QuizHome } from './pages/Quiz'
import ReaderHome, { ReaderContent, ReaderText } from './pages/Reader'
import Review from './pages/Review'

function NotFound() {
  const { t } = useApp()
  return <div className="page"><p className="empty">{t('common.pageNotFound')}</p></div>
}

function Screens() {
  const { data, error } = useContent()
  return (
    <>
      <Splash ready={!!data || !!error} />
      <Shell>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/read" element={<ReaderHome />} />
          <Route path="/read/content/:id" element={<ReaderContent />} />
          <Route path="/read/:id" element={<ReaderText />} />
          <Route path="/review" element={<Review />} />
          <Route path="/browse/:kind" element={<Browse />} />
          <Route path="/library" element={<Library />} />
          <Route path="/quiz" element={<QuizHome />} />
          <Route path="/quiz/:section" element={<Quiz />} />
          <Route path="/me" element={<Me />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </Shell>
    </>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <ContentProvider>
        <AppProvider>
          <Screens />
        </AppProvider>
      </ContentProvider>
    </BrowserRouter>
  )
}
