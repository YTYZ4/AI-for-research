FROM node:24-bookworm-slim
WORKDIR /app
COPY --chown=node:node classroom.mjs server.mjs THIRD_PARTY.txt ./
RUN mkdir /app/data && chown node:node /app/data
ENV PORT=7860 HOST_BIND=0.0.0.0 DATA_DIR=/app/data
USER node
EXPOSE 7860
CMD ["node","server.mjs"]
