import React from "react";
import {
  AppBar,
  Box,
  Container,
  CssBaseline,
  Tab,
  Tabs,
  Toolbar,
  Typography,
} from "@mui/material";

import ApplicationsView from "./views/ApplicationsView";
import DocumentsView from "./views/DocumentsView";
import PrepView from "./views/PrepView";

export default function App() {
  const [tab, setTab] = React.useState(0);

  return (
    <>
      <CssBaseline />
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" sx={{ flex: 1 }}>
            Job Hunt CRM + Interview Prep
          </Typography>
          <Tabs
            value={tab}
            onChange={(_, v) => setTab(v)}
            textColor="inherit"
            indicatorColor="secondary"
          >
            <Tab label="Applications" />
            <Tab label="Documents" />
            <Tab label="Prep" />
          </Tabs>
        </Toolbar>
      </AppBar>

      <Box sx={{ py: 3 }}>
        <Container maxWidth="lg">
          {tab === 0 && <ApplicationsView />}
          {tab === 1 && <DocumentsView />}
          {tab === 2 && <PrepView />}
        </Container>
      </Box>
    </>
  );
}
