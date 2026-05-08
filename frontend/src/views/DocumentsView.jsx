import React from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  Stack,
  TextField,
  Typography,
} from "@mui/material";

import { api } from "../api";

export default function DocumentsView() {
  const [company, setCompany] = React.useState("");
  const [file, setFile] = React.useState(null);

  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState(null);
  const [docs, setDocs] = React.useState([]);

  async function refresh() {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listDocuments(company.trim() ? company.trim() : null);
      setDocs(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  async function onUpload() {
    setError(null);
    try {
      await api.uploadPdf({ company: company.trim(), file });
      setFile(null);
      await refresh();
    } catch (e) {
      setError(e.message);
    }
  }

  async function onIndex(docId) {
    setError(null);
    try {
      await api.indexDocument(docId);
      await refresh();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <Stack spacing={2}>
      <Card variant="outlined">
        <CardContent>
          <Typography variant="h6">PDF Upload</Typography>
          {error && (
            <Alert severity="error" sx={{ mt: 2 }}>
              {error}
            </Alert>
          )}
          <Stack direction={{ xs: "column", sm: "row" }} spacing={2} sx={{ mt: 2 }}>
            <TextField
              label="Company"
              size="small"
              value={company}
              onChange={(e) => setCompany(e.target.value)}
            />
            <Button variant="outlined" component="label">
              Choose PDF
              <input
                hidden
                type="file"
                accept="application/pdf"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
              />
            </Button>
            <Button
              variant="contained"
              onClick={onUpload}
              disabled={!company.trim() || !file}
            >
              Upload
            </Button>
            <Button variant="text" onClick={refresh}>
              Refresh list
            </Button>
          </Stack>
          {file && (
            <Typography sx={{ mt: 1 }} color="text.secondary">
              Selected: {file.name}
            </Typography>
          )}
        </CardContent>
      </Card>

      <Card variant="outlined">
        <CardContent>
          <Stack direction="row" justifyContent="space-between" alignItems="center">
            <Typography variant="h6">Documents</Typography>
            {loading && <CircularProgress size={18} />}
          </Stack>

          <Box sx={{ mt: 2, display: "grid", gap: 1 }}>
            {docs.map((d) => (
              <Card key={d.id} variant="outlined">
                <CardContent>
                  <Stack direction={{ xs: "column", sm: "row" }} spacing={2} alignItems="center">
                    <Box sx={{ flex: 1 }}>
                      <Typography>{d.filename}</Typography>
                      <Typography color="text.secondary" variant="body2">
                        {d.company} • {d.uploaded_at}
                      </Typography>
                    </Box>
                    <Button variant="outlined" onClick={() => onIndex(d.id)}>
                      Index
                    </Button>
                  </Stack>
                </CardContent>
              </Card>
            ))}
            {!docs.length && (
              <Typography color="text.secondary">No documents yet.</Typography>
            )}
          </Box>
        </CardContent>
      </Card>
    </Stack>
  );
}
