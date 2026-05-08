import React from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  Divider,
  List,
  ListItemButton,
  ListItemText,
  Stack,
  TextField,
  Typography,
} from "@mui/material";

import { api } from "../api";

export default function ApplicationsView() {
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState(null);
  const [apps, setApps] = React.useState([]);
  const [selectedId, setSelectedId] = React.useState(null);

  const [company, setCompany] = React.useState("");
  const [roleTitle, setRoleTitle] = React.useState("");

  const [detail, setDetail] = React.useState(null);
  const [contacts, setContacts] = React.useState([]);
  const [notes, setNotes] = React.useState([]);
  const [interviews, setInterviews] = React.useState([]);

  async function refreshList() {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listApplications();
      setApps(data);
      if (!selectedId && data.length) setSelectedId(data[0].id);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  React.useEffect(() => {
    refreshList();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  React.useEffect(() => {
    async function loadDetail() {
      if (!selectedId) {
        setDetail(null);
        return;
      }
      setError(null);
      try {
        const [a, c, n, i] = await Promise.all([
          api.getApplication(selectedId),
          api.listContacts(selectedId),
          api.listNotes(selectedId),
          api.listInterviews(selectedId),
        ]);
        setDetail(a);
        setContacts(c);
        setNotes(n);
        setInterviews(i);
      } catch (e) {
        setError(e.message);
      }
    }
    loadDetail();
  }, [selectedId]);

  async function onCreate() {
    setError(null);
    try {
      const created = await api.createApplication({ company, role_title: roleTitle });
      setCompany("");
      setRoleTitle("");
      await refreshList();
      setSelectedId(created.id);
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <Box sx={{ display: "grid", gridTemplateColumns: "320px 1fr", gap: 2 }}>
      <Card variant="outlined">
        <CardContent>
          <Typography variant="h6">Applications</Typography>
          <Stack spacing={1} sx={{ mt: 2 }}>
            <TextField
              size="small"
              label="Company"
              value={company}
              onChange={(e) => setCompany(e.target.value)}
            />
            <TextField
              size="small"
              label="Role title"
              value={roleTitle}
              onChange={(e) => setRoleTitle(e.target.value)}
            />
            <Button
              variant="contained"
              onClick={onCreate}
              disabled={!company.trim() || !roleTitle.trim()}
            >
              Add
            </Button>
          </Stack>

          <Divider sx={{ my: 2 }} />

          {loading ? (
            <Box sx={{ display: "flex", justifyContent: "center", py: 4 }}>
              <CircularProgress size={24} />
            </Box>
          ) : (
            <List dense disablePadding>
              {apps.map((a) => (
                <ListItemButton
                  key={a.id}
                  selected={a.id === selectedId}
                  onClick={() => setSelectedId(a.id)}
                >
                  <ListItemText
                    primary={a.company}
                    secondary={`${a.role_title} • ${a.stage}`}
                  />
                </ListItemButton>
              ))}
            </List>
          )}
        </CardContent>
      </Card>

      <Card variant="outlined">
        <CardContent>
          <Stack direction="row" justifyContent="space-between" alignItems="center">
            <Typography variant="h6">Details</Typography>
            <Button size="small" onClick={refreshList}>Refresh</Button>
          </Stack>

          {error && (
            <Alert severity="error" sx={{ mt: 2 }}>
              {error}
            </Alert>
          )}

          {!detail ? (
            <Typography sx={{ mt: 2 }} color="text.secondary">
              Select an application.
            </Typography>
          ) : (
            <Stack spacing={2} sx={{ mt: 2 }}>
              <Box>
                <Typography variant="subtitle2">Company</Typography>
                <Typography>{detail.company}</Typography>
              </Box>
              <Box>
                <Typography variant="subtitle2">Role</Typography>
                <Typography>{detail.role_title}</Typography>
              </Box>
              {detail.job_description && (
                <Box>
                  <Typography variant="subtitle2">Job description</Typography>
                  <Typography sx={{ whiteSpace: "pre-wrap" }}>{detail.job_description}</Typography>
                </Box>
              )}

              <Divider />

              <Box>
                <Typography variant="subtitle1">Contacts</Typography>
                {contacts.length ? (
                  <List dense>
                    {contacts.map((c) => (
                      <ListItemText
                        key={c.id}
                        primary={`${c.name}${c.role ? ` (${c.role})` : ""}`}
                        secondary={c.notes || c.email || ""}
                      />
                    ))}
                  </List>
                ) : (
                  <Typography color="text.secondary">None</Typography>
                )}
              </Box>

              <Box>
                <Typography variant="subtitle1">Notes</Typography>
                {notes.length ? (
                  <List dense>
                    {notes.map((n) => (
                      <ListItemText key={n.id} primary={n.content} />
                    ))}
                  </List>
                ) : (
                  <Typography color="text.secondary">None</Typography>
                )}
              </Box>

              <Box>
                <Typography variant="subtitle1">Interviews</Typography>
                {interviews.length ? (
                  <List dense>
                    {interviews.map((i) => (
                      <ListItemText
                        key={i.id}
                        primary={i.interview_type}
                        secondary={i.scheduled_at || i.notes || ""}
                      />
                    ))}
                  </List>
                ) : (
                  <Typography color="text.secondary">None</Typography>
                )}
              </Box>
            </Stack>
          )}
        </CardContent>
      </Card>
    </Box>
  );
}
