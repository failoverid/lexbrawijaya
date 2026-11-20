import { Navigate, Route, Routes } from "react-router-dom";
import { AppShell } from "@/components/AppShell";
import { AskPage } from "@/pages/AskPage";
import { DocumentDetailPage } from "@/pages/DocumentDetailPage";
import { DocumentsPage } from "@/pages/DocumentsPage";
import { PlaceholderPage } from "@/pages/PlaceholderPage";

export default function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<Navigate to="/tanya" replace />} />
        <Route path="tanya" element={<AskPage />} />
        <Route path="tanya/:runId" element={<AskPage />} />
        <Route path="dokumen" element={<DocumentsPage />} />
        <Route path="dokumen/:id" element={<DocumentDetailPage />} />
        <Route
          path="riwayat"
          element={<PlaceholderPage title="Riwayat" text="Riwayat percakapan akan muncul di sini." />}
        />
        <Route path="*" element={<Navigate to="/tanya" replace />} />
      </Route>
    </Routes>
  );
}
