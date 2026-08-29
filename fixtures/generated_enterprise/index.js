import express from "express";
import userRouter from "./routes/User.js";
import workspaceRouter from "./routes/Workspace.js";
import projectRouter from "./routes/Project.js";
import taskRouter from "./routes/Task.js";
import commentRouter from "./routes/Comment.js";
import auditEventRouter from "./routes/AuditEvent.js";

const app=express(); app.use(express.json());
app.use("/api/v1/users",userRouter);
app.use("/api/v1/workspaces",workspaceRouter);
app.use("/api/v1/projects",projectRouter);
app.use("/api/v1/tasks",taskRouter);
app.use("/api/v1/comments",commentRouter);
app.use("/api/v1/auditEvents",auditEventRouter);

export default app;