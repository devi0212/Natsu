import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { Shell } from './components/Shell'
import { AppProvider } from './lib/app'
import { ContentProvider } from './lib/content'
import Browse from './pages/Browse'
import Home from './pages/Home'
import Library from './pages/Library'
import Me from './pages/Me'
import Quiz, { QuizHome } from './pages/Quiz'
import ReaderHome, { ReaderContent, ReaderText } from './pages/Reader'
import Review from './pages/Review'

export default function App() {
  return (
    <BrowserRouter>
      <ContentProvider>
        <AppProvider>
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
              <Route path="*" element={<div className="page"><p className="empty">ページが見つかりません</p></div>} />
            </Routes>
          </Shell>
        </AppProvider>
      </ContentProvider>
    </BrowserRouter>
  )
}
