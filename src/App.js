import React from 'react';
import { BrowserRouter, Routes, Route, Link, useParams } from 'react-router-dom';
import NotebookViewer from './NotebookViewer';

const DEMO_NOTEBOOKS = [
  { id: 'nbview-demo.ipynb', label: 'nbview MIME demo (structured directives)' },
  { id: 'SnakeRL2-nbview.ipynb', label: 'SnakeRL2 full notebook (nbview retrofit)' },
  { id: 'SnakeRL2-sample.ipynb', label: 'SnakeRL2 excerpt (legacy shebangs)' },
];

function NotebookRoute() {
  const { notebookId } = useParams();
  return (
    <NotebookViewer
      notebookPath={`${process.env.PUBLIC_URL || ''}/notebooks/${notebookId}`}
      backLink={(
        <Link
          to="/"
          style={{
            position: 'absolute',
            top: 16,
            left: 16,
            color: '#1e40af',
            textDecoration: 'none',
            fontFamily: "'Source Serif 4', serif",
          }}
        >
          ← Demo index
        </Link>
      )}
    />
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={(
            <div style={{ maxWidth: 720, margin: '4rem auto', fontFamily: 'system-ui, sans-serif', padding: '0 1rem' }}>
              <h1>notebook-renderer</h1>
              <p>
                React renderer for Jupyter notebooks. Supports structured
                {' '}
                <code>application/vnd.nbview.v1+json</code>
                {' '}
                directives and legacy stdout shebangs.
              </p>
              <ul>
                {DEMO_NOTEBOOKS.map((nb) => (
                  <li key={nb.id} style={{ marginBottom: 8 }}>
                    <Link to={`/notebook/${nb.id}`}>{nb.label}</Link>
                  </li>
                ))}
              </ul>
            </div>
          )}
        />
        <Route path="/notebook/:notebookId" element={<NotebookRoute />} />
      </Routes>
    </BrowserRouter>
  );
}
