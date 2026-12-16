
const API_URL =
    process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export interface HealthResponse {
    status: string;
    service: string;
}

export async function getApiHealth(): Promise<HealthResponse> {
    const response = await fetch(`${API_URL}/api/v1/health`, {
        cache: "no-store",
    });

    if (!response.ok) {
        throw new Error(`API request failed: ${response.status}`);
    }

    return response.json();
}
