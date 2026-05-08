import React from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Divider,
  Stack,
  TextField,
  Typography,
} from "@mui/material";

import { api } from "../api";

export default function PrepView() {
  const [company, setCompany] = React.useState("");
  const [query, setQuery] = React.useState("microservices scalability and observability");
  const [error, setError] = React.useState(null);
  const [pack, setPack] = React.useState(null);
  const [loading, setLoading] = React.useState(false);

  async function onPrep() {
    setLoading(true);
    setError(null);
    try {
      const data = await api.prep({ company: company.trim(), query: query.trim(), top_k: 5 });
      setPack(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <Stack spacing={2}>
      <Card variant="outlined">
        <CardContent>
          <Typography variant="h6">Interview Prep Pack</Typography>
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
            <TextField
              label="RAG query"
              size="small"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              sx={{ flex: 1 }}
            />
            <Button
              variant="contained"
              onClick={onPrep}
              disabled={!company.trim() || loading}
            >
              {loading ? "Working…" : "Prep me"}
            </Button>
          </Stack>
        </CardContent>
      </Card>

      {pack && (
        <Card variant="outlined">
          <CardContent>
            <Typography variant="h6">Result</Typography>
            <Divider sx={{ my: 2 }} />

            <Box sx={{ display: "grid", gap: 2 }}>
              <Box>
                <Typography variant="subtitle2">Application</Typography>
                {pack.application ? (
                  <Typography>{pack.application.company} — {pack.application.role_title} ({pack.application.stage})</Typography>
                ) : (
                  <Typography color="text.secondary">No application found for that company.</Typography>
                )}
              </Box>

              <Box>
                <Typography variant="subtitle2">Upcoming interviews</Typography>
                {pack.upcoming_interviews?.length ? (
                  pack.upcoming_interviews.map((i) => (
                    <Typography key={i.id}>
                      - {i.interview_type} • {i.scheduled_at} • {i.interviewer_names}
                    </Typography>
                  ))
                ) : (
                  <Typography color="text.secondary">None</Typography>
                )}
              </Box>

              <Box>
                <Typography variant="subtitle2">Notes</Typography>
                {pack.notes?.length ? (
                  pack.notes.slice(0, 3).map((n) => <Typography key={n.id}>- {n.content}</Typography>)
                ) : (
                  <Typography color="text.secondary">None</Typography>
                )}
              </Box>

              <Box>
                <Typography variant="subtitle2">RAG results</Typography>
                {pack.rag_results?.length ? (
                  pack.rag_results.slice(0, 5).map((r) => (
                    <Typography key={r.chunk_id} sx={{ whiteSpace: "pre-wrap" }}>
                      - ({r.score.toFixed(3)}) {r.text}
                    </Typography>
                  ))
                ) : (
                  <Typography color="text.secondary">No indexed documents (or no matches).</Typography>
                )}
              </Box>
            </Box>
          </CardContent>
        </Card>
      )}
    </Stack>
  );
}
