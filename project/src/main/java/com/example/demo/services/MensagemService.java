package com.example.demo.services;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import org.springframework.http.ResponseEntity;
import org.springframework.messaging.handler.annotation.SendTo;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Service;
import com.example.demo.dtos.MensagemDTO;
import com.example.demo.model.Grupo;
import com.example.demo.model.Mensagem;
import com.example.demo.repository.GrupoRepository;
import com.example.demo.repository.MensagemRepository;
import lombok.RequiredArgsConstructor;

@RequiredArgsConstructor
@Service
public class MensagemService {

    private final MensagemRepository mensagemRepository;
    private final GrupoRepository grupoRepository;

    // o template permite enviar manualmente a mensagem para o tópico
    private final SimpMessagingTemplate template;

    private final List<String> keysEmEspera;
  
    public ResponseEntity<String> criarMensagem(MensagemDTO mensagemDTO) {

        if (mensagemDTO.getIdemKey() == null) {
            return ResponseEntity.badRequest().body("IdemKey ausente.");
        }
        
        if (this.keysEmEspera.contains(mensagemDTO.getIdemKey())) {
            // uma request com essa idemKey já está sendo processada. Retorno código 102 -
            // Processing
            return ResponseEntity.status(102).body("A mensagem já está sendo processada");
        }
        
        this.keysEmEspera.add(mensagemDTO.getIdemKey());
        
        // // simulando tempo de processamento
        // try {
        //     Thread.sleep(20000);
        // } catch (InterruptedException e) {
        //     e.printStackTrace();
        // }

        Mensagem mensagem = new Mensagem();
        mensagem.setConteudo(mensagemDTO.getConteudo());
        mensagem.setTimestamp(LocalDateTime.now());
        mensagem.setNickname(mensagemDTO.getNickname());

        if (mensagemDTO.getGrupoId() != null) {
            Optional<Grupo> grupo = grupoRepository.findById(mensagemDTO.getGrupoId());
            if (grupo.isPresent()) {
                mensagem.setGrupo(grupo.get());
            } else {
                return ResponseEntity.badRequest().body("Grupo não existente.");
            }
        } else {
            return ResponseEntity.badRequest().body("ID de grupo ausente.");
        }

        mensagemRepository.save(mensagem);
        
        // enviando manualmente para o tópico
        Long grupoId = mensagemDTO.getGrupoId();
        mensagemDTO.setTimestamp(mensagem.getTimestamp().toString());
        template.convertAndSend("/topic/" + grupoId, mensagemDTO);

        // this.keysEmEspera.remove(mensagemDTO.getIdemKey());
        return ResponseEntity.ok().body("Mensagem registrada.");
    }

    public List<Mensagem> listarMensagens() {
        return this.mensagemRepository.findAll();
    }

}
