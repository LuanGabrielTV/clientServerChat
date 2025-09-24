package com.example.demo.repository;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;
import com.example.demo.model.Mensagem;

@Repository 
public interface MensagemRepository extends JpaRepository<Mensagem, Long> {
    
    @Query(value="select * from (select * from mensagem as m where m.grupo_id=?1 and m.timestamp > ?2 order by m.timestamp DESC limit ?3) as msgs order by id ASC;", nativeQuery = true)
    List<Mensagem> listarMensagensPorGrupo(String grupoId, String cursor, int limite);
}