import type { NextRequest } from "next/server";

const internalApiBaseUrl = process.env.INTERNAL_API_BASE_URL ?? "http://backend:8000";

type RouteContext = {
  params: Promise<{
    path?: string[];
  }>;
};

function buildBackendUrl(request: NextRequest): string {
  const backendPath = request.nextUrl.pathname.replace(/^\/api\/?/, "/");
  const target = new URL(`${internalApiBaseUrl}${backendPath}`);
  target.search = request.nextUrl.search;
  return target.toString();
}

function buildProxyHeaders(request: NextRequest): Headers {
  const headers = new Headers();
  const contentType = request.headers.get("content-type");
  const cookie = request.headers.get("cookie");
  const accept = request.headers.get("accept");

  if (contentType) {
    headers.set("content-type", contentType);
  }

  if (cookie) {
    headers.set("cookie", cookie);
  }

  if (accept) {
    headers.set("accept", accept);
  }

  return headers;
}

function buildResponseHeaders(response: Response): Headers {
  const headers = new Headers();

  for (const headerName of ["content-type", "content-disposition", "set-cookie", "location"]) {
    const headerValue = response.headers.get(headerName);
    if (headerValue) {
      headers.set(headerName, headerValue);
    }
  }

  return headers;
}

export async function proxyRequest(request: NextRequest, context: RouteContext): Promise<Response> {
  await context.params;
  const response = await fetch(buildBackendUrl(request), {
    method: request.method,
    headers: buildProxyHeaders(request),
    body: request.method === "GET" || request.method === "HEAD" ? undefined : request.body,
    cache: "no-store",
    redirect: "manual",
  });

  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers: buildResponseHeaders(response),
  });
}
