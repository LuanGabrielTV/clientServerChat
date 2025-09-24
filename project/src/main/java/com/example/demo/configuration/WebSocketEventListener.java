package com.example.demo.configuration;

import org.springframework.context.event.EventListener;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.messaging.simp.stomp.StompHeaderAccessor;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.messaging.*;
import lombok.RequiredArgsConstructor;

import java.util.List;

@RequiredArgsConstructor
@Component
public class WebSocketEventListener {

    private final List<String> listadeSessoes;
    private final SimpMessagingTemplate template;
    private int NUMERO_MAX_DE_CLIENTES = 2;

    @EventListener
    public void handleWebSocketConnectListener(SessionConnectEvent event) {

        imprimirSessoes();
    }

    public void imprimirSessoes() {
        System.out.print("[");
        for (String sessao : listadeSessoes) {
            System.out.print(sessao + "\t");
        }
        System.out.println("]");
    }

    @EventListener
    public void handleWebSocketConnected(SessionConnectedEvent event) {
        StompHeaderAccessor accessor = StompHeaderAccessor.wrap(event.getMessage());
        String sessionId = accessor.getSessionId();
        System.out.println("New WebSocket connection: sessionId = " + sessionId);
        listadeSessoes.add(sessionId);
        
        template.convertAndSend("/control/", listadeSessoes.getLast());

        if (listadeSessoes.size() > NUMERO_MAX_DE_CLIENTES) {
            // estoura o limite de conexoes
            System.out.println("DESCONECTANDO " + listadeSessoes.get(0));
            template.convertAndSend("/control/", "FORCE-DISCONNECT " + listadeSessoes.get(0));
            listadeSessoes.remove(0);
            imprimirSessoes();
        }
        // System.out.println("WebSocket session fully established");
    }

    @EventListener
    public void handleWebSocketSubscribeListener(SessionSubscribeEvent event) {
        StompHeaderAccessor accessor = StompHeaderAccessor.wrap(event.getMessage());
        System.out.println("Session " + accessor.getSessionId() + " subscribed to " + accessor.getDestination());
    }

    @EventListener
    public void handleWebSocketDisconnectListener(SessionDisconnectEvent event) {
        String sessionId = event.getSessionId();
        listadeSessoes.remove(sessionId);
        System.out.println("WebSocket disconnected: sessionId = " + sessionId);
    }

    // public Map<String, String> getActiveSessions() {
    // return sessionUserMap;
    // }
}
